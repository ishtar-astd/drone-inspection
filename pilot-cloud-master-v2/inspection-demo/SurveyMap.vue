<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, ref, watch } from 'vue'
import { along, distance, interpolate, metresPerPixel, sample, size, validate, type Point } from './planner'
import Icon from './Icon.vue'
import district from './district.png'

const poly = defineModel<Point[]>('poly', { required: true })
const drawing = defineModel<boolean>('drawing', { required: true })
const props = defineProps<{ route: Point[], launching: boolean, climb: number, altitude: number }>()
const emit = defineEmits<{ notice: [string], skip: [] }>()
const frame = ref<HTMLElement>()
const safe = ref<HTMLElement>()
const w = ref(1000), h = ref(740)
const zoom = ref(1)
const center = ref({ x: size.width / 2, y: size.height / 2 })
const scale = computed(() => Math.max(w.value / size.width, h.value / size.height) * zoom.value)
const pointText = (points: Point[]) => points.map(p => p.x + ',' + p.y).join(' ')
const screen = (p: Point): Point => ({
  x: (p.x - center.value.x) * scale.value + w.value / 2,
  y: (p.y - center.value.y) * scale.value + h.value / 2,
})
function local(e: PointerEvent | WheelEvent) {
  const box = frame.value!.getBoundingClientRect()
  return { x: center.value.x + (e.clientX - box.left - w.value / 2) / scale.value,
    y: center.value.y + (e.clientY - box.top - h.value / 2) / scale.value }
}
const origin = computed(() => screen({ x: 0, y: 0 }))
const distanceBar = computed(() => {
  const metres = [100, 50, 25, 10, 5, 2, 1].find(m => m / metresPerPixel * scale.value <= 100) ?? 1
  return { metres, width: metres / metresPerPixel * scale.value }
})
const limit = (val: number, lo: number, hi: number) => Math.max(lo, Math.min(val, hi))
function move(p: Point) {
  const dx = w.value / scale.value / 2, dy = h.value / scale.value / 2
  center.value = { x: limit(p.x, dx, size.width - dx), y: limit(p.y, dy, size.height - dy) }
}
function magnify(factor: number, anchor = center.value) {
  if (props.launching) return
  const old = zoom.value
  zoom.value = limit(old * factor, 1, 5)
  move(interpolate(anchor, center.value, old / zoom.value))
}
function fit() {
  const points = poly.value.length ? poly.value : sample
  const xs = points.map(p => p.x), ys = points.map(p => p.y)
  const x = Math.min(...xs), y = Math.min(...ys)
  const dx = Math.max(...xs) - x, dy = Math.max(...ys) - y
  const view = safe.value!
  const desired = Math.min(view.clientWidth / (dx || 1), view.clientHeight / (dy || 1))
  zoom.value = limit(desired / Math.max(w.value / size.width, h.value / size.height), 1, 4)
  move({ x: x + dx / 2 + (w.value / 2 - view.offsetLeft - view.clientWidth / 2) / scale.value,
    y: y + dy / 2 + (h.value / 2 - view.offsetTop - view.clientHeight / 2) / scale.value })
}

const backup = ref<Point[]>([])
const previous = ref<Point[][]>([])
const cursor = ref<Point>()
const editing = ref<Point[]>()
const nodes = computed(() => (editing.value || poly.value).map(screen))
const invalid = computed(() => editing.value && validate(editing.value))
const canUndo = computed(() => drawing.value ? poly.value.length > 0 : previous.value.length > 0)
const hideRoute = ref(false)
const flyPath = computed(() => props.route.map(screen))
const trail = computed(() => along(flyPath.value, Math.max(0, props.climb - 0.34) * 0.32))
const aircraft = computed(() => trail.value[trail.value.length - 1])
const arrows = computed(() => {
  const result: string[] = []
  flyPath.value.forEach((p, i, path) => {
    const q = path[i+1]
    if (!q || distance(p,q) < 75) return
    const angle = Math.atan2(q.y-p.y,q.x-p.x) * 180 / Math.PI
    const mid = interpolate(p,q,0.5)
    result.push('translate(' + mid.x + ' ' + mid.y + ') rotate(' + angle + ')')
  })
  return result
})
function save(points: Point[]) {
  previous.value = [...previous.value.slice(-20), points]
}
function begin() {
  backup.value = poly.value
  drawing.value = true
  hideRoute.value = false
  poly.value = []
  cursor.value = undefined
}
function cancel() {
  poly.value = backup.value
  drawing.value = false
}
function finish() {
  const error = validate(poly.value)
  if (error) return emit('notice', error)
  save(backup.value)
  drawing.value = false
  hideRoute.value = false
  fit()
  emit('notice', '航线规划完成')
}
function undo() {
  if (drawing.value) poly.value = poly.value.slice(0,-1)
  else if (previous.value.length) poly.value = previous.value.pop()!
}
function clear() {
  if (!drawing.value) save(poly.value)
  poly.value = []
}
function reset() {
  drawing.value = false
  poly.value = sample
  previous.value = []
  hideRoute.value = false
  zoom.value = 1
  move({ x: size.width / 2, y: size.height / 2 })
}
defineExpose({ begin, finish, cancel, reset, fit })

let drag: { id: number, node: number, x: number, y: number, center: Point, moved: boolean } | null = null
function down(e: PointerEvent, node = -1) {
  if (props.launching || drag || e.button !== 0) return
  drag = { id: e.pointerId, node, x: e.clientX, y: e.clientY, center: center.value, moved: false }
  frame.value!.setPointerCapture(e.pointerId)
}
function motion(e: PointerEvent) {
  if (drawing.value && e.pointerType !== 'touch') cursor.value = local(e)
  if (!drag || e.pointerId !== drag.id) return
  const dx = e.clientX - drag.x, dy = e.clientY - drag.y
  if (!drag.moved && Math.hypot(dx,dy) < 4) return
  drag.moved = true
  if (drag.node < 0) {
    move({ x: drag.center.x - dx / scale.value, y: drag.center.y - dy / scale.value })
  } else {
    const p = local(e)
    const index = drag.node
    editing.value = poly.value.map((v,i) => i === index ?
      { x: limit(p.x,0,size.width), y: limit(p.y,0,size.height) } : v)
  }
}
function up(e: PointerEvent) {
  if (!drag || drag.id !== e.pointerId) return
  const { moved, node } = drag
  drag = null
  if (editing.value) {
    if (invalid.value && !drawing.value) emit('notice', invalid.value)
    else {
      if (!drawing.value) save(poly.value)
      poly.value = editing.value
    }
    editing.value = undefined
  }
  if (moved || !drawing.value) return
  const p = local(e)
  const points = poly.value
  if (points.length >= 3 && (node === 0 || distance(points[0], p) * scale.value < 12)) return finish()
  if (node >= 0 || (points.length && distance(points[points.length - 1],p) * scale.value < 6)) return
  if (points.length >= 60) return emit('notice','最多支持 60 个顶点，请完成绘制')
  poly.value = [...points, p]
}
function stopDrag() {
  drag = null
  editing.value = undefined
}
function key(e: KeyboardEvent) {
  if (!drawing.value || props.launching || !frame.value?.offsetWidth || document.querySelector('dialog[open]')) return
  if ((e.target as HTMLElement)?.matches('input')) return
  if (e.key === 'Enter' && (e.target as HTMLElement)?.matches('button')) return
  if (e.key === 'Escape') cancel()
  if (e.key === 'Enter') finish()
  if (e.key === 'Backspace' || (e.ctrlKey && e.key.toLowerCase() === 'z')) { e.preventDefault(); undo() }
}
const resize = new ResizeObserver(([entry]) => {
  if (!entry.contentRect.width) return
  w.value = entry.contentRect.width
  h.value = entry.contentRect.height
  move(center.value)
})
onMounted(() => {
  resize.observe(frame.value!)
  window.addEventListener('keydown', key)
})
onBeforeUnmount(() => {
  resize.disconnect()
  window.removeEventListener('keydown', key)
})
watch(() => props.launching, value => {
  if (value) { hideRoute.value = false; fit() }
})
</script>

<template>
  <section class="map" :class="{ drawing, launching }" aria-label="巡检范围与航线">
    <div ref="frame" class="surface" @wheel.prevent="magnify($event.deltaY < 0 ? 1.2 : 1/1.2, local($event))"
      @pointerdown="down($event)" @pointermove="motion" @pointerup="up" @pointercancel="stopDrag"
      @pointerleave="cursor = undefined" @dblclick.prevent="drawing && poly.length >= 3 && finish()">
      <img :src="district" class="terrain" alt="住宅区示意底图" draggable="false"
        :style="{ width: size.width * scale + 'px', height: size.height * scale + 'px',
          transform: 'translate(' + origin.x + 'px,' + origin.y + 'px)' }" />
      <svg class="overlay" width="100%" height="100%">
        <polygon v-if="nodes.length > 2" :points="pointText(nodes)" class="zone"
          :class="{ sketch: drawing, invalid: !drawing && invalid }"/>
        <polyline v-if="drawing && nodes.length" :points="pointText(nodes)" class="border"/>
        <polyline v-if="drawing && cursor && nodes.length && !editing"
          :points="pointText([nodes[nodes.length-1], screen(cursor), nodes[0]])" class="border preview"/>
        <g v-if="flyPath.length && !drawing && !hideRoute && !editing" class="route-lines">
          <polyline class="flight-line" :points="pointText(flyPath)" />
          <path v-for="(pos,i) in arrows" :key="i" :transform="pos" class="arrow" d="M-6-5 3 0-6 5" />
          <circle v-for="(p,i) in flyPath" :key="'wp'+i" :cx="p.x" :cy="p.y" r="3" class="waypoint"/>
          <polyline v-if="launching" :points="pointText(trail)" class="travelled" />
          <g v-for="(p,i) in [flyPath[0],flyPath[flyPath.length-1]]" :key="'label'+i"
            :transform="'translate('+p.x+' '+p.y+')'">
            <circle r="13" stroke="white" stroke-width="2" :fill="i ? '#f66a43' : '#0db87b'" />
            <text text-anchor="middle" y="4.8" font-size="14" font-weight="bold" fill="white">{{ i ? '终' : '起' }}</text>
          </g>
        </g>
        <g v-if="!launching">
          <g v-for="(p,i) in nodes" :key="i" class="node" @pointerdown.stop="down($event,i)">
            <circle :cx="p.x" :cy="p.y" r="12" fill="transparent"/>
            <circle :cx="p.x" :cy="p.y" :r="drawing && i===0 ? 7 : 5"/>
          </g>
        </g>
        <g v-if="launching && aircraft" :transform="'translate('+aircraft.x+' '+aircraft.y+')'" class="aircraft">
          <circle r="30" fill="#efbd89" opacity=".24"/><circle r="20" fill="#28202e" stroke="#efbd89" stroke-width="2"/>
          <path d="M-8-8 8 8M-8 8 8-8" stroke="white" stroke-width="3"/>
          <circle v-for="p in [[-8,-8],[8,8],[-8,8],[8,-8]]" :key="String(p)" :cx="p[0]" :cy="p[1]" r="4" stroke="white" stroke-width="1.8" fill="#28202e"/>
          <path d="M0-8 4 1 0 6-4 1z" fill="#ffe0bd"/>
        </g>
      </svg>
    </div>

    <div v-if="!launching" class="tools glass">
      <button v-if="drawing" class="tool-label active" @click="finish"><Icon name="check"/>完成绘制</button>
      <button v-else class="tool-label" @click="begin"><Icon name="polygon"/>绘制范围</button>
      <i></i>
      <button v-if="drawing" title="取消绘制" aria-label="取消绘制" @click="cancel"><Icon name="close"/></button>
      <button v-else class="pan" title="定位巡检范围" aria-label="居中显示" @click="fit"><Icon name="locate"/></button>
      <button title="撤销" aria-label="撤销" :disabled="!canUndo" @click="undo"><Icon name="undo"/></button>
      <button title="清空范围" aria-label="清空范围" :disabled="!poly.length" @click="clear"><Icon name="trash"/></button>
    </div>
    <p v-if="drawing" class="draw-tip glass">已选 {{ poly.length }} 点，{{ poly.length < 3 ? '点击地图添加顶点，至少 3 个' : '点击首点或双击完成绘制' }}</p>
    <div v-if="launching" class="flight-banner glass" role="status">
      <span class="signal"></span>{{ climb < 0.7 ? '模拟起飞中' : '已到达巡检高度' }}
      <b>{{ Math.round(altitude * Math.min(1,climb/0.7)) }} m</b>
      <button @click="emit('skip')">切换画面<Icon name="right"/></button>
    </div>

    <div class="compass glass" aria-label="地图朝向正北"><b>N</b>
      <svg width="26" height="31" viewBox="0 0 26 31">
        <path d="M13 0 20 16 13 13 6 16Z" fill="#ff645c"/><path d="M13 31 20 16 13 13 6 16Z" fill="#eef7ff"/>
      </svg>
    </div>
    <div v-if="!launching" class="map-controls">
      <div class="glass">
        <button title="放大" aria-label="放大" :disabled="zoom>=5" @click="magnify(1.25)"><Icon name="plus"/></button>
        <button title="缩小" aria-label="缩小" :disabled="zoom<=1" @click="magnify(0.8)"><Icon name="minus"/></button>
      </div>
      <button class="glass" :title="hideRoute?'显示航线':'隐藏航线'" aria-label="航线图层" :aria-pressed="!hideRoute"
        :disabled="drawing || !flyPath.length" @click="hideRoute=!hideRoute"><Icon name="layers"/></button>
    </div>
    <div ref="safe" class="safe-region"></div>
    <div class="map-key glass"><div class="legend"><i></i>巡检范围<i class="line"></i>飞行航线</div>
    <div class="scale"><span :style="{width:distanceBar.width+'px'}">{{ distanceBar.metres }} m</span>示意底图</div></div>
  </section>
</template>
