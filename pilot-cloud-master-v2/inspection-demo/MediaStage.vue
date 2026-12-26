<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, ref, watch } from 'vue'
import { type Media, type Finding } from './media'
import Icon from './Icon.vue'

const props = defineProps<{ media: Media, results: boolean }>()
const focused = defineModel<number>('focused', { required: true })
const marking = defineModel<boolean>('marking', { required: true })
const emit = defineEmits<{ notice: [string], replace: [] }>()
const canvas = ref<HTMLElement>()
const viewport = ref<HTMLElement>()
const broken = ref(false)
const width = ref(0), height = ref(0)
const vw = ref(0), vh = ref(0)
const example = computed(() => props.media.kind === 'sample')
const resize = new ResizeObserver(([entry]) => {
  vw.value = entry.contentRect.width
  vh.value = entry.contentRect.height
})
onMounted(() => resize.observe(viewport.value!))
onBeforeUnmount(() => resize.disconnect())

const frame = computed(() => {
  if (!width.value || !height.value) return {}
  // The model inspects the whole image, including buildings along its edges.
  const ratio = Math.min(vw.value / width.value, vh.value / height.value)
  const w = width.value * ratio, h = height.value * ratio
  return { width: w + 'px', height: h + 'px',
    left: (vw.value-w) / 2 + 'px', top: (vh.value-h) / 2 + 'px' }
})
function imageReady(e: Event) {
  const img = e.target as HTMLImageElement
  width.value = img.naturalWidth
  height.value = img.naturalHeight
}
function focus(i: number) {
  focused.value = i
}
defineExpose({ focus })

const draft = ref<Finding>()
let start: { x:number, y:number, id:number } | undefined
function pos(e: PointerEvent) {
  const box = canvas.value!.getBoundingClientRect()
  const clamp = (v: number) => Math.max(0, Math.min(1, v))
  return { x: clamp((e.clientX - box.left) / box.width), y: clamp((e.clientY - box.top) / box.height) }
}
function down(e: PointerEvent) {
  if (!marking.value || e.button!==0 || start) return
  canvas.value!.setPointerCapture(e.pointerId)
  start = { ...pos(e), id: e.pointerId }
}
function move(e: PointerEvent) {
  if (!start || start.id!==e.pointerId) return
  const end = pos(e)
  draft.value = {
    title: '手动标注', source: '手动',
    x: Math.min(start.x,end.x), y: Math.min(start.y,end.y),
    width: Math.abs(end.x-start.x), height: Math.abs(end.y-start.y),
  }
}
function finish(e: PointerEvent) {
  if (!start || start.id!==e.pointerId) return
  move(e)
  const rect = draft.value!
  const box = canvas.value!.getBoundingClientRect()
  if (rect.width * box.width < 9 || rect.height * box.height < 9) {
    emit('notice','请按住并拖出建筑范围')
  } else {
    props.media.findings.push(rect)
    focused.value = props.media.findings.length-1
    marking.value = false
  }
  start = undefined
  draft.value = undefined
}
function style(f: Finding) {
  return { left: f.x*100+'%', top: f.y*100+'%', width: f.width*100+'%', height: f.height*100+'%' }
}
watch(marking, () => {
  start = undefined
  draft.value = undefined
})
</script>
<template>
  <section class="viewer" :class="{ inspecting:results }" aria-label="巡检影像预览">
    <div ref="viewport" class="viewport">
      <div v-if="broken" class="error">
        <Icon name="info"/><b>无法读取照片</b>
        <span>请更换为有效的 JPG、PNG 或 WebP 照片</span>
        <button class="accent" @click="emit('replace')">更换文件</button>
      </div>
      <div v-else class="frame" :style="frame" ref="canvas" :class="{ marking }"
        @pointerdown="down" @pointermove="move" @pointerup="finish" @pointercancel="marking=false">
        <img :src="media.url" :alt="media.name" draggable="false" @load="imageReady" @error="broken=true"/>
        <template v-if="results">
          <template v-for="(f,i) in media.findings" :key="i">
            <button class="outline" :class="{selected:focused===i}"
              :style="style(f)" @click="focus(i)">
              <span :class="{inset:f.y < 0.11, end:f.x > 0.5}">{{ String(i+1).padStart(2,'0') }} {{ f.confidence == null ? f.title : Math.round(f.confidence * 100)+'%' }}</span>
            </button>
          </template>
          <div v-if="draft" class="outline draft" :style="style(draft)"></div>
        </template>
      </div>
      <div v-if="!broken" class="camera-label glass">
        <span class="signal"></span>{{ example ? '示例影像' : '本地照片' }}
        <span v-if="results">{{ media.prediction?.cached ? '离线检测记录' : '建筑核查' }}</span>
      </div>
      <div v-if="!broken && example && !results" class="reticle"></div>
      <div v-if="marking && !broken" class="guide glass">拖动框选疑似违建</div>
    </div>
  </section>
</template>
