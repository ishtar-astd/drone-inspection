<script setup lang="ts">
import { computed, ref, nextTick, onBeforeUnmount, watch } from 'vue'
import DemoHeader from './DemoHeader.vue'
import SurveyMap from './SurveyMap.vue'
import MediaStage from './MediaStage.vue'
import Icon from './Icon.vue'
import drone from '../src/assets/images/大疆无人机.png'
import { area, length, metresPerPixel, plan, sample } from './planner'
import { checkModel, detect, clock, example, openMedia, type Media } from './media'

const embedded = window.self !== window.top && new URLSearchParams(location.search).get('embedded') === '1'
const stage = ref(embedded ? 1 : 0)
const map = ref<InstanceType<typeof SurveyMap>>()
const viewer = ref<InstanceType<typeof MediaStage>>()
const help = ref<HTMLDialogElement>()
const params = [
  { key: 'height', label: '飞行高度', unit: 'm', min: 20, max: 200, step: 10 },
  { key: 'speed', label: '飞行速度', unit: 'm/s', min: 1, max: 20, step: 1 },
  { key: 'spacing', label: '航线间距', unit: 'm', min: 10, max: 100, step: 5 },
] as const
const defaults = { height: 100, speed: 8, spacing: 35 }
const settings = ref({ ...defaults })
const poly = ref(sample)
const drawing = ref(false)
const route = computed(() => drawing.value ? [] : plan(poly.value, settings.value.spacing))
const duration = computed(() => clock(Math.ceil(length(route.value) * metresPerPixel / settings.value.speed + settings.value.height / 4)))
const stats = computed(() => [
  { label: '巡检面积', value: (area(poly.value) / 10000).toFixed(2) + ' 公顷' },
  { label: '航线长度', value: (length(route.value) * metresPerPixel / 1000).toFixed(2) + ' km' },
  { label: '航点数量', value: route.value.length + ' 个' },
  { label: '预计用时', value: duration.value },
])
const launching = ref(false)
const climb = ref(0)
const flown = ref(false)
const notice = ref('')
const dragging = ref(false)
const picker = ref<HTMLInputElement>()
const files = ref<Media[]>([])
const current = ref(0)
const sampleMedia = ref(example)
const media = computed(() => files.value[current.value] ?? sampleMedia.value)
const online = ref<boolean>()
const busy = ref(false)
const threshold = ref(40)
const detectionError = ref('')
const count = computed(() => media.value.findings.filter(f => f.source === '算法').length)
let request: AbortController | undefined
let reveal: number
checkModel().then(ok => { online.value = ok })

async function recognize(force = false) {
  const photo = media.value
  request?.abort()
  request = undefined
  busy.value = false
  detectionError.value = ''
  const value = threshold.value / 100
  if (!force && photo.prediction?.threshold === value && !photo.prediction.cached) return
  const task = request = new AbortController()
  const timeout = window.setTimeout(() => task.abort(), 45000)
  busy.value = true
  focused.value = -1
  marking.value = false
  photo.findings = photo.findings.filter(f => f.source === '手动')
  photo.prediction = undefined
  try {
    const result = await detect(photo, value, task.signal)
    if (request !== task) return
    online.value = !result.prediction.cached
    photo.findings = [...result.findings, ...photo.findings]
    photo.prediction = result.prediction
  } catch (e) {
    if (request !== task) return
    detectionError.value = e instanceof Error ? e.message : '检测失败，请重试'
    checkModel().then(ok => { online.value = ok })
  } finally {
    clearTimeout(timeout)
    if (request === task) busy.value = false
  }
}
const marking = ref(false)
const focused = ref(-1)
let toastTimer: number
let animation: number
function notify(text: string) {
  notice.value = text
  window.clearTimeout(toastTimer)
  toastTimer = window.setTimeout(() => notice.value = '', 2400)
}
function setNumber(p: typeof params[number], el: EventTarget | null) {
  const input = el as HTMLInputElement
  const value = input.valueAsNumber
  if (Number.isFinite(value)) settings.value[p.key] = Math.max(p.min, Math.min(p.max, Math.round(value)))
  input.value = String(settings.value[p.key])
}
function release() {
  files.value.forEach(f => URL.revokeObjectURL(f.url))
  files.value = []
  current.value = 0
}
function selectFiles(list?: FileList | File[] | null) {
  dragging.value = false
  if (!list?.length) return
  const selected = Array.from(list).map(openMedia).filter((m): m is Media => !!m)
  const skipped = list.length - selected.length
  if (picker.value) picker.value.value = ''
  if (!selected.length) return notify('请选择不超过 32 MB 的 JPG、PNG 或 WebP 照片')
  release()
  files.value = selected
  notify('已载入 ' + selected.length + ' 份素材' + (skipped ? '，跳过 ' + skipped + ' 个无效文件' : ''))
}
function reset() {
  settings.value = { ...defaults }
  map.value?.reset()
  flown.value = false
  notify('已恢复示例范围和默认参数，保留当前素材')
}
function switchStage(i: number) {
  if (launching.value) return
  clearTimeout(reveal)
  if (drawing.value && i !== 0) return notify('请先完成或取消绘制')
  if (stage.value === i) return
  marking.value = false
  focused.value = -1
  stage.value = i
  notice.value = ''
}
function start() {
  if (drawing.value) return map.value?.finish()
  if (!route.value.length) return map.value?.begin()
  launching.value = true
  climb.value = 0
  notice.value = ''
  const t0 = performance.now()
  const time = window.matchMedia('(prefers-reduced-motion: reduce)').matches ? 650 : 4300
  function step(t: number) {
    climb.value = Math.max(0, Math.min(1,(t-t0) / time))
    if (climb.value >= 1) enterFlight()
    else animation = requestAnimationFrame(step)
  }
  animation = requestAnimationFrame(step)
}
function enterFlight() {
  cancelAnimationFrame(animation)
  launching.value = false
  flown.value = true
  switchStage(1)
  reveal = window.setTimeout(() => switchStage(2), 1400)
}
function returnTo(target: 'back' | 'plan' | 'video') {
  if (!embedded) return switchStage(0)
  window.parent.postMessage({
    type:'inspection:' + target, files: files.value.map(m => m.file).filter(Boolean),
  }, location.origin)
}
function receive(e: MessageEvent) {
  if (!embedded || e.source !== window.parent || e.origin !== location.origin) return
  if (e.data?.type === 'inspection:photos') selectFiles(e.data.files)
  if (e.data?.type === 'inspection:view') {
    if (Number.isFinite(e.data.height)) settings.value.height = e.data.height
    if (Number.isFinite(e.data.speed)) settings.value.speed = e.data.speed
    enterFlight()
  }

}
if (embedded) window.addEventListener('message', receive)
function stop() {
  cancelAnimationFrame(animation)
  launching.value = false
  climb.value = 0
  notify('已取消模拟起飞')
}
async function showMap(action: 'draw' | 'focus' | 'reset') {
  if (launching.value) return
  switchStage(0)
  await nextTick()
  if (action === 'reset') reset()
  else if (action === 'draw' && !drawing.value) map.value?.begin()
  else if (action === 'focus') requestAnimationFrame(() => map.value?.fit())
}
async function toggleFull() {
  try {
    if (document.fullscreenElement) await document.exitFullscreen()
    else await document.documentElement.requestFullscreen()
  } catch { notify('此浏览器不支持全屏') }
}
watch([media, stage], () => {
  focused.value = -1
  marking.value = false
  if (stage.value === 2) recognize()
  else {
    request?.abort()
    request = undefined
    busy.value = false
  }
})
watch([route, settings], () => { flown.value = false }, {deep: true})
onBeforeUnmount(() => {
  window.removeEventListener('message',receive)
  clearTimeout(reveal)
  request?.abort()
  request = undefined
  window.clearTimeout(toastTimer)
  cancelAnimationFrame(animation)
  release()
})
</script>
<template>
  <DemoHeader v-if="!embedded" :stage="stage" :busy="launching" @change="switchStage" @help="help?.showModal()"
    @draw="showMap('draw')" @focus-map="showMap('focus')" @upload="picker?.click()" @reset="showMap('reset')" @full="toggleFull"/>
  <input class="file-input" type="file" multiple ref="picker" accept=".jpg,.jpeg,.png,.webp"
    @change="selectFiles(picker?.files)" />
  <main :class="{ viewing:stage!==0, planning:!stage, lifting:launching }">
    <SurveyMap v-if="!embedded" ref="map" v-show="!stage" v-model:poly="poly" v-model:drawing="drawing" :route="route"
      :launching="launching" :climb="climb" :altitude="settings.height" @skip="enterFlight" @notice="notify"/>
    <MediaStage v-if="stage" :key="media.url" ref="viewer" :media="media" :results="stage===2"
      v-model:marking="marking" v-model:focused="focused" @notice="notify" @replace="picker?.click()"/>
    <div class="dashboard-container">
      <aside v-if="!stage" class="left-cards">
        <section class="module-card monitor">
          <div class="card-header">
            <h2>无人机监控</h2>
            <button class="subtle" title="使用说明" aria-label="演示说明" @click="help?.showModal()">{{ embedded ? '演示模式' : '操作说明' }} <Icon name="help"/></button>
          </div>
          <div class="card-body">
            <div class="machine">
              <div>
                <strong>DJI Mavic 3</strong>
                <div class="machine-info">
                  <span class="online"><i></i>{{ launching ? '起飞中' : '待起飞' }}</span>
                  <span class="battery" aria-label="模拟电量 98%"><i></i>98%</span>
                </div>
              </div>
              <img :src="drone" alt="DJI 无人机"/>
            </div>
            <div class="status info-row" role="status">
              <span class="symbol"><Icon :name="route.length && !launching?'check':'route'"/></span>
              <div><small>航线状态</small><b>{{ launching?'模拟起飞中':drawing?'已添加 '+poly.length+' 个顶点':route.length?'航线规划完成':'请绘制巡检范围' }}</b></div>
            </div>
            <div class="target info-row">
              <span class="symbol"><Icon name="scan"/></span>
              <div><small>巡检任务</small><b>违章违规建筑巡检</b></div>
            </div>
          </div>
        </section>
        <section class="module-card params">
          <div class="card-header">
            <h2>航线参数</h2>
            <button class="subtle" :disabled="launching" @click="reset"><Icon name="reset"/>重置</button>
          </div>
          <div class="card-body">
            <div v-for="p in params" :key="p.key" class="param">
              <label :for="p.key"><Icon :name="p.key"/>{{ p.label }}</label>
              <div class="stepper">
                <button :disabled="launching||settings[p.key]<=p.min" :aria-label="'减少'+p.label"
                  @click="settings[p.key]=Math.max(p.min,settings[p.key]-p.step)"><Icon name="minus"/></button>
                <input :id="p.key" type="number" :min="p.min" :max="p.max" :step="p.step" :value="settings[p.key]"
                  :disabled="launching" @change="setNumber(p,$event.target)" @keydown.enter="($event.target as HTMLInputElement).blur()" />
                <small>{{ p.unit }}</small>
                <button :disabled="launching||settings[p.key]>=p.max" :aria-label="'增加'+p.label"
                  @click="settings[p.key]=Math.min(p.max,settings[p.key]+p.step)"><Icon name="plus"/></button>
              </div>
            </div>
          </div>
          <footer>
            <button v-if="drawing" class="secondary" @click="map?.cancel()">取消绘制</button>
            <button v-else-if="route.length && !launching" class="secondary" @click="map?.begin()">重新绘制</button>
            <button v-if="!launching" class="primary" :disabled="drawing&&poly.length<3" @click="start">
              <Icon :name="drawing?'check':route.length?'takeoff':'polygon'"/>
              {{ drawing?'完成绘制':route.length?'模拟起飞':'绘制范围' }}
            </button>
            <button v-else-if="launching" class="primary abort" @click="stop">取消起飞</button>
          </footer>
        </section>
      </aside>
      <aside class="right-cards">
        <section v-if="stage" class="module-card">
          <div class="card-header">
            <h2>{{ stage===1 ? '巡检画面' : '违建识别' }}</h2>
            <button v-if="embedded" class="subtle" @click="returnTo('back')">返回飞行</button>
            <button class="subtle" @click="returnTo('plan')"><Icon name="return"/>航线规划</button>
          </div>
          <div class="card-body telemetry" v-if="stage===1">
            <div><span>任务状态</span><b>{{ flown ? '模拟巡检中' : '素材预览' }}</b></div>
            <div><span>飞行高度</span><b>{{ settings.height }} m</b></div>
            <div><span>巡检速度</span><b>{{ settings.speed }} m/s</b></div>
          </div>
        </section>
        <section class="module-card media-picker">
          <div class="card-header">
            <h2>巡检素材</h2>
            <button v-if="embedded" class="subtle" @click="returnTo('video')"><Icon name="camera"/>巡检视频</button>
            <button v-if="files.length" class="subtle" :disabled="launching" @click="release">恢复示例</button>
            <span v-else class="optional">{{ stage===0?'可选':'示例素材' }}</span>
          </div>
          <div class="card-body">
            <button v-if="!files.length && !stage" class="drop" :class="{ dragging }" :disabled="launching"
              @click="picker?.click()" @dragover.prevent="dragging=true" @dragleave="dragging=false"
              @drop.prevent="!launching && selectFiles($event.dataTransfer?.files)">
              <Icon name="upload"/><b>选择巡检照片</b><small>JPG、PNG、WebP · 单张 ≤ 32 MB</small>
            </button>
            <div v-else class="chosen">
              <button class="file-select" :disabled="launching" title="更换素材" @click="picker?.click()">
                <Icon name="layers"/>
                <span>{{ media.name }}</span><Icon name="upload"/>
              </button>
              <div class="paging" v-if="files.length>1">
                <button :disabled="launching || current===0" aria-label="上一份素材" @click="current--"><Icon name="left"/></button>
                {{ current+1 }} / {{ files.length }}
                <button :disabled="launching || current===files.length-1" aria-label="下一份素材" @click="current++"><Icon name="right"/></button>
              </div>
            </div>
            <p v-if="!stage && !files.length" class="hint">未上传时，起飞后将展示示例影像</p>
            <p v-else-if="files.length && !stage" class="hint">照片仅传给本机检测服务，不保存原图</p>
          </div>
        </section>
        <section v-if="!stage" class="module-card survey">
          <div class="card-header"><h2>航线统计</h2></div>
          <div class="card-body metrics">
            <div v-for="s in stats" :key="s.label"><small>{{ s.label }}</small><b>{{ route.length ? s.value : '—' }}</b></div>
          </div>
        </section>
        <section v-if="stage===2" class="module-card results">
          <div class="card-header">
            <h2>检测结果 <span>{{ count }}</span></h2>
            <button class="accent" :disabled="busy" @click="marking=!marking"><Icon name="box"/>{{ marking?'取消框选':'手动框选' }}</button>
          </div>
          <div class="card-body">
            <div class="row">
              <label for="threshold">置信度阈值 {{ threshold }}%</label>
              <button class="accent" :disabled="busy" @click="recognize(true)"><Icon name="reset"/>重新检测</button>
            </div>
            <input id="threshold" type="range" min="5" max="95" step="5" v-model.number="threshold" :disabled="busy" @change="recognize()"/>
            <div class="prediction" role="status">
              <p v-if="busy" class="online">YOLOv12 正在检测照片…</p>
              <p v-else-if="detectionError" class="hint issue">{{ detectionError }}</p>
              <template v-else-if="media.prediction">
                <p class="hint model">{{ media.prediction.model }} · {{ media.prediction.cached ? '离线检测记录' : media.prediction.elapsedMs+' ms' }}</p>
                <p v-if="!count" class="hint">当前阈值下未检测到建筑。</p>
                <p v-else class="hint">模型仅识别建筑目标，是否违建需人工核查。</p>
              </template>
            </div>
            <div v-for="(item,i) in media.findings" :key="i" class="result-row" :class="{ focused:focused===i }">
              <button class="finding" @click="viewer?.focus(i)">
                <b>{{ String(i+1).padStart(2,'0') }}</b>{{ item.title }}
                <small v-if="item.confidence!==undefined">{{ (item.confidence*100).toFixed(1) }}%</small>
              </button>
              <button v-if="item.source==='手动'" aria-label="删除标注" @click="media.findings.splice(i,1);focused=-1"><Icon name="trash"/></button>
              <Icon v-else name="right"/>
            </div>
          </div>
        </section>
        <section v-if="!stage" class="module-card detection">
          <div class="card-header"><h2>违建识别</h2></div>
          <div class="card-body">
            <div class="row"><span>YOLOv12 · 建筑检测</span>
              <span :class="online?'online':'pending'">{{ online===undefined?'连接中':online?'本机已连接':'服务未连接' }}</span>
            </div>
            <div class="actions">
              <button class="secondary" :disabled="launching||drawing" @click="switchStage(1)"><Icon name="camera"/>巡检画面</button>
              <button class="secondary" :disabled="launching||drawing" @click="switchStage(2)"><Icon name="scan"/>检测照片</button>
            </div>
          </div>
        </section>
        <footer v-else class="module-card">
          <button v-if="stage===1" class="primary" @click="switchStage(2)"><Icon name="scan"/>检测照片</button>
          <button v-else class="primary" @click="switchStage(1)"><Icon name="camera"/>返回巡检画面</button>
        </footer>
      </aside>
    </div>
    <div v-if="notice" class="toast glass" role="status">{{ notice }}</div>
  </main>
  <dialog ref="help" @click.self="help?.close()">
    <div>
      <div class="heading"><h1>违建巡检演示</h1><button aria-label="关闭说明" @click="help?.close()"><Icon name="close"/></button></div>
      <ol>
        <li>点击“绘制范围”，在底图上依次点选至少三个顶点。点击首点、双击或按 Enter 完成绘制。拖动顶点可调整边界。</li>
        <li>修改航线参数，按需选择本地照片。可一次选择多个文件，在巡检画面中翻页。</li>
        <li>点击“模拟起飞”，画面将在爬升后自动切换。系统将自动检测当前照片，点击检测结果可突出显示建筑。</li>
      </ol>
      <p>演示不控制真机。照片只发送至本机 YOLOv12 服务。建筑框供人工核查。未启动服务时，内置示意图可查看 40% 阈值下的离线检测记录。</p>
    </div>
  </dialog>
</template>
