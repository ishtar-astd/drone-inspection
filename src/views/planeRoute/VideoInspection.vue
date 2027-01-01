<script setup lang="ts">
import DetectionBox from './DetectionBox.vue'
import { computed, onBeforeUnmount, onMounted, ref, shallowRef } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { Document } from '@element-plus/icons-vue'
import { generateReport, getReplay, readReport, type Detection } from '../FlightReport/videoReport'
import { UploadFilled, Film, VideoPlay, VideoPause, RefreshLeft, View, Hide, FullScreen,
  Download, Aim, FolderOpened, Back, Close, Warning } from '@element-plus/icons-vue'
import { clock, number, useInspectionPlayback } from './useInspectionPlayback'
import { convertVideo, detectVideo, host, offline, serviceInfo, type VideoResult } from './videoDetection'

const picker = ref<HTMLInputElement>()
const movie = ref<HTMLElement>()
const info = shallowRef<Awaited<ReturnType<typeof serviceInfo>>>()
const checked = ref(false)
const current = shallowRef<AbortController>()
const result = shallowRef<VideoResult>()
const { video, playing, ready, failed, at, boxes, selected, overlay, sync, onPlay, onPause,
  seek, play, toggle, locate } = useInspectionPlayback(() => result.value)
const source = ref('')
const name = ref('')
const dimensions = ref('')
const duration = ref(0)
const ratio = ref(16/9)
const rate = ref(10)
const confidence = ref(40)
const status = ref('')
const percent = ref(0)
const error = ref('')
const dragging = ref(false)
const converted = ref(false)
const busy = computed(() => !!current.value)
const updated = computed(() => result.value && (result.value.fps !== rate.value ||
  result.value.threshold !== confidence.value/100))
let file: Blob | undefined
const route = useRoute()
const router = useRouter()
const appending = ref(route.query.append === '1' && !!readReport())
const completed = shallowRef<Detection>()
const restored = getReplay()
let restoreTime: number | undefined

onMounted(() => {
  if (!restored || route.query.resume !== restored.detection.id) return
  const d = restored.detection
  setVideo(restored.file, d.name, d.converted)
  completed.value = d
  result.value = d.result
  rate.value = d.result.fps
  confidence.value = Math.round(d.result.threshold*100)
  restoreTime = Number(route.query.at) || 0
})

async function openReport() {
  if (!completed.value || !file || busy.value) return
  video.value?.pause()
  const controller = new AbortController()
  current.value = controller
  status.value = '正在提取巡检关键帧'
  percent.value = 0
  try {
    const persisted = await generateReport(completed.value, file, appending.value, controller.signal)
    if (controller.signal.aborted) return
    if (!persisted) ElMessage.warning('当前报告仅保留在内存中，刷新前请导出')
    await router.push({name:'Data_analysis',query:{inspection:'video'}})
  } catch {
    if (!controller.signal.aborted) error.value = '报告生成失败，请重试'
  } finally {
    if (controller === current.value) current.value = undefined
  }
}

let retry: ReturnType<typeof setTimeout> | undefined
let disposed = false
let checking = false
async function checkService() {
  if (checking || disposed) return
  clearTimeout(retry)
  checking = true
  try { info.value = await serviceInfo() }
  catch { info.value = undefined }
  finally {
    checked.value = true
    checking = false
    if (!info.value && !disposed) retry = setTimeout(checkService, 5000)
  }
}
onMounted(checkService)

function cancel() {
  current.value?.abort()
  current.value = undefined
  status.value = ''
}
function clear() {
  cancel()
  video.value?.pause()
  onPause()
  if (source.value) URL.revokeObjectURL(source.value)
  source.value = ''
  file = undefined
  name.value = dimensions.value = error.value = ''
  at.value = duration.value = 0
  converted.value = ready.value = failed.value = false
  selected.value = -1
  result.value = undefined
  completed.value = undefined
  restoreTime = undefined
  overlay.value = true
}
onBeforeUnmount(() => {
  disposed = true
  clearTimeout(retry)
  clear()
})

function setVideo(blob: Blob, filename: string, isConverted = false) {
  clear()
  file = blob
  name.value = filename
  converted.value = isConverted
  source.value = URL.createObjectURL(blob)
}
function selectVideo(files: FileList | null) {
  dragging.value = false
  if (busy.value || !files?.length) return
  const item = files[0]
  if (files.length !== 1) error.value = '请一次导入一段视频'
  else if (!/\.(mp4|mov|m4v|webm|avi)$/i.test(item.name)) error.value = '请选择 MP4、MOV、M4V、WebM 或 AVI 视频'
  else if (!item.size || item.size > 8 * 1024 ** 3) error.value = '视频不能为空或超过 8 GB'
  else setVideo(item, item.name)
  if (picker.value) picker.value.value = ''
}
function leave(event: DragEvent) {
  const el = event.currentTarget as HTMLElement
  if (!(event.relatedTarget instanceof Node) || !el.contains(event.relatedTarget)) dragging.value = false
}
function metadata() {
  const v = video.value
  if (!v?.videoWidth) return
  ratio.value = v.videoWidth / v.videoHeight
  dimensions.value = v.videoWidth + ' × ' + v.videoHeight
  duration.value = Number.isFinite(v.duration) ? v.duration : 0
  if (restoreTime !== undefined) {
    seek(Math.min(duration.value,Math.max(0,restoreTime)))
    restoreTime = undefined
  }
  if (duration.value > 1800) error.value = '视频超过 30 分钟，请先截取片段'
}

async function run(task: 'example' | 'convert' | 'detect') {
  if (busy.value) return
  const controller = new AbortController()
  current.value = controller
  const { signal } = controller
  const progress = (label: string, value: number) => {
    if (!signal.aborted) { status.value = label; percent.value = value }
  }
  video.value?.pause()
  error.value = ''
  try {
    if (task === 'example') {
      progress('加载示例', 0)
      const response = await fetch(host + '/inspection-media/rooftops.mp4', { signal })
      if (!response.ok) throw new Error('未找到示例视频')
      const sample = await response.blob()
      if (!signal.aborted) setVideo(sample, 'DJI_0722 · 实拍示例.mp4')
    } else if (file && task === 'convert') {
      progress('本机转码中', 0)
      const output = await convertVideo(file, signal)
      if (!signal.aborted) setVideo(output, name.value, true)
    } else if (file && ready.value && task === 'detect') {
      progress('准备检测', 0)
      result.value = undefined
      completed.value = undefined
      selected.value = -1
      const data = await detectVideo(file, rate.value, confidence.value/100, signal, progress)
      if (signal.aborted) return
      result.value = data
      completed.value = {id:crypto.randomUUID?.() ?? String(Date.now()),name:name.value,dimensions:dimensions.value,converted:converted.value,
        duration:duration.value,detected:new Date().toLocaleString('sv-SE'),result:data}
      overlay.value = true
      seek(Math.max(0, (data.tracks[0]?.start ?? 0)/data.fps - .5))
      if (data.tracks.length) await play()
    }
  } catch (e) {
    if (!signal.aborted) {
      error.value = e instanceof TypeError ? offline : (e as Error).message
      checkService()
    }
  } finally {
    if (current.value === controller) current.value = undefined
  }
}

function save() {
  if (!result.value) return
  const data = JSON.stringify({ filename: name.value, duration: duration.value, ...result.value })
  const a = document.createElement('a')
  a.href = URL.createObjectURL(new Blob([data], { type: 'application/json' }))
  a.download = name.value.replace(/\.[^.]*$/, '') + '-建筑检测.json'
  a.click()
  setTimeout(() => URL.revokeObjectURL(a.href), 2000)
}
function fullscreen() {
  if (document.fullscreenElement) document.exitFullscreen()
  else movie.value?.requestFullscreen().catch(() => { error.value = '当前浏览器不支持全屏显示' })
}
</script>

<template>
  <div class="video-inspector" :class="{ dragging }" @dragover.prevent="dragging = !busy"
    @dragleave="leave" @drop.prevent="selectVideo($event.dataTransfer?.files ?? null)">
    <input ref="picker" hidden type="file" accept=".mp4,.mov,.m4v,.webm,.avi"
      @change="selectVideo(($event.target as HTMLInputElement).files)"/>
    <section ref="movie" class="movie">
      <div class="bar">
        <el-icon :size="20"><Film/></el-icon>
        <strong :title="name">{{ name || '巡检视频' }}</strong>
        <small v-if="source" class="dimensions">{{ dimensions }}{{ converted ? '　已转码' : '' }}</small>
        <button v-if="source" class="end link" :disabled="busy" @click="picker?.click()">
          <el-icon><FolderOpened/></el-icon>更换视频
        </button>
        <button v-if="source" :disabled="busy" aria-label="移除视频" @click="clear"><el-icon :size="19"><Close/></el-icon></button>
        <RouterLink v-else class="end link" to="/planeRoute/editLine"><el-icon><Back/></el-icon>二维航线规划</RouterLink>
      </div>

      <div v-if="!source" class="dropzone">
        <video class="background" aria-hidden="true" muted playsinline preload="auto"
          :src="host + '/inspection-media/rooftops.mp4#t=4'"/>
        <div class="prompt">
          <el-icon :size="56"><UploadFilled/></el-icon>
          <h1>{{ appending ? '追加巡检视频' : '导入航拍视频' }}</h1>
          <p>拖放视频到这里，或从本机选择文件</p>
          <div class="choices">
            <button class="primary" :disabled="busy" @click="picker?.click()">选择视频</button>
            <button class="secondary" :disabled="busy || !info" @click="run('example')">
              <el-icon :size="18"><VideoPlay/></el-icon>使用示例视频
            </button>
          </div>
          <small>MP4、MOV、M4V、WebM、AVI　单个文件 ≤ 8 GB，最长 30 分钟</small>
        </div>
      </div>
      <template v-else>
        <div class="projection">
          <div class="film" :style="{width:'min(100%, ' + (ratio * 100) + 'cqh)', aspectRatio:String(ratio)}">
            <video :key="source" ref="video" :src="source" :aria-label="name" muted playsinline preload="auto"
              @click="toggle" @loadedmetadata="metadata" @loadeddata="ready = true" @error="failed = true; ready = false"
              @playing="onPlay" @pause="onPause" @ended="onPause" @seeked="sync"/>
            <template v-if="ready && overlay && result">
              <DetectionBox v-for="box in boxes" :key="box.id" :box="box" :selected="selected === box.id"/>
            </template>
          </div>
          <div v-if="failed" class="fallback">
            <el-icon :size="36"><Warning/></el-icon>
            <p>{{ converted ? '浏览器无法播放转码视频，请更换文件' : '当前浏览器无法直接播放这段视频' }}</p>
            <button v-if="!converted" class="secondary" :disabled="busy || !info" @click="run('convert')">本机转码为 MP4</button>
          </div>
        </div>
        <div class="transport">
          <button :aria-label="playing ? '暂停视频' : '播放视频'" :disabled="!ready" @click="toggle">
            <el-icon :size="26"><VideoPause v-if="playing"/><VideoPlay v-else/></el-icon>
          </button>
          <span>{{ clock(at) }}</span>
          <div class="timeline">
            <div v-if="result" class="markers">
              <i v-for="(t,id) in result.tracks" :key="id" :class="{ active:selected === id }"
                :style="{left:(100*t.start/result.frames)+'%',width:(100*(t.end-t.start+1)/result.frames)+'%'}"/>
            </div>
            <input type="range" min="0" :max="duration" step="0.01" :value="at" :disabled="!ready"
              aria-label="视频进度" @input="seek(($event.target as HTMLInputElement).valueAsNumber)"/>
          </div>
          <span>{{ clock(duration) }}</span>
          <button aria-label="重新播放" :disabled="!ready" @click="seek(0); play()"><el-icon><RefreshLeft/></el-icon></button>
          <button v-if="result" class="link" :aria-pressed="overlay" :aria-label="overlay ? '隐藏检测框' : '显示检测框'" @click="overlay = !overlay">
            <el-icon><View v-if="overlay"/><Hide v-else/></el-icon><span>{{ overlay ? '隐藏检测框' : '显示检测框' }}</span>
          </button>
          <button aria-label="切换全屏" @click="fullscreen"><el-icon><FullScreen/></el-icon></button>
        </div>
      </template>
      <p v-if="error" role="alert">{{ error }} <button aria-label="关闭提示" @click="error=''"><el-icon><Close/></el-icon></button></p>
    </section>

    <aside>
      <section class="settings">
        <h2>检测设置 <span class="end service" :class="{online:info}">{{ !checked ? '正在连接' : info ? '服务在线' : '未连接' }}</span></h2>
        <div class="body">
          <p v-if="appending" class="append-tip">将追加至当前巡检报告 <button class="link" @click="appending=false">改为新报告</button></p>
          <p v-if="info" class="model">{{ info.model }} <span>{{ info.device === 'cuda' ? 'GPU 加速' : 'CPU' }}</span></p>
          <p v-else-if="checked">{{ offline }} <button class="link" @click="checkService">重新连接</button></p>
          <div class="label">每秒分析帧数</div>
          <div class="rates">
            <button v-for="f in [5,10,30]" :key="f" :aria-pressed="rate===f" :disabled="busy" @click="rate=f">{{ f }} 帧</button>
          </div>
          <label class="label" for="confidence">轨迹平均置信度下限 <b>{{ confidence }}%</b></label>
          <input id="confidence" type="range" min="20" max="90" step="5" v-model.number="confidence" :disabled="busy"/>
          <template v-if="busy">
            <div class="label" role="status">{{ status }} <b v-if="percent">{{ percent }}%</b></div>
            <progress max="100" :value="percent || undefined"></progress>
            <button class="secondary wide" @click="cancel">取消处理</button>
          </template>
          <button v-else class="wide" :class="result?'secondary':'primary'" :disabled="!info || !ready || duration>1800 || !duration" @click="run('detect')">
            <el-icon :size="18"><Aim/></el-icon>{{ result ? '重新检测' : '开始检测' }}
          </button>
          <button v-if="result && !busy" class="primary wide report-link" @click="openReport">
            <el-icon :size="18"><Document/></el-icon>{{ appending ? '合并分析并生成报告' : '分析并生成报告' }}
          </button>
          <small v-if="updated">设置已更改，重新检测后生效</small>
        </div>
      </section>
      <section class="results">
        <h2>目标轨迹 <b v-if="result">{{ result.tracks.length }}</b>
          <button v-if="result" class="link end" @click="save"><el-icon><Download/></el-icon>导出 JSON</button>
        </h2>
        <div v-if="result" class="summary">
          <p>当前画面 <b>{{ boxes.length }}</b> 处　已分析 {{ result.frames }} 帧</p>
          <small>每秒 {{ result.fps }} 帧　阈值 {{ Math.round(result.threshold*100) }}%　用时 {{ (result.elapsedMs/1000).toFixed(1) }} 秒</small>
        </div>
        <div v-if="result?.tracks.length" class="tracks">
          <button v-for="(track,id) in result.tracks" :key="id" class="track" :class="{active:selected===id}" @click="locate(id)">
            <b>{{ number(id) }}</b>
            <span>building<small>{{ clock(track.start/result.fps) }} – {{ clock((track.end+1)/result.fps) }}</small></span>
            <span class="peak">{{ (track.peak*100).toFixed(1) }}%<small>峰值置信度</small></span>
            <el-icon><Aim/></el-icon>
          </button>
        </div>
        <div v-else class="empty">
          <el-icon :size="33"><Aim/></el-icon>
          <p v-if="result">未发现符合条件的稳定轨迹</p>
          <p v-else>{{ busy ? '正在处理视频' : '等待检测' }}</p>
          <small>{{ result ? '可以降低置信度下限后重新检测' : '检测完成后可点击轨迹定位到关键帧' }}</small>
        </div>
        <p class="note">仅在本机处理。轨迹可能重复，是否违建需人工核查。</p>
      </section>
    </aside>
    <div v-if="dragging" class="drag-mask">松开鼠标导入视频</div>
  </div>
</template>
<style scoped src="./video-inspection.css"></style>
