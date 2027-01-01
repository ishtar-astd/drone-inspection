import type { VideoResult } from '../planeRoute/videoDetection'
import { buildingLabel, number } from '../planeRoute/useInspectionPlayback.ts'

export interface Detection {
  id: string
  name: string
  detected: string
  duration: number
  dimensions: string
  converted: boolean
  result: VideoResult
}
export interface Evidence {
  frame: number
  count: number
  image: string
}
export interface Review {
  id: string
  start: number
  end: number
  peak: number
  best: number
  status: string
  note: string
}
export interface SourceReport extends Omit<Detection, 'result'> {
  fps: number
  threshold: number
  frames: number
  model: string
  hits: number
  maxCount: number
  evidence: Evidence[]
  tracks: Review[]
}
export interface Report {
  inspector: string
  location: string
  date: string
  comment: string
  sources: SourceReport[]
}
export const reviewStates = ['待核查','已核查','已排除']
const key = 'inspection.video.report.v1'
let latest: Report | undefined
// The video file and full detection stream stay in memory only for the last replay.
let playback: { detection: Detection, file: Blob } | undefined
export function getReplay() { return playback }
export function readReport(): Report | undefined {
  if (!latest) {
    try {
      const saved = JSON.parse(sessionStorage.getItem(key) || 'null')
      if (saved?.sources?.length) latest = saved
    } catch { /* Storage may be disabled. */ }
  }
  return latest
}
export function saveReport(report: Report) {
  latest = report
  try {
    sessionStorage.setItem(key, JSON.stringify(report))
    return true
  } catch {
    try { sessionStorage.removeItem(key) } catch { /* memory only */ }
    return false
  }
}

export const pct = (n:number) => (100*n).toFixed(1) + '%'
export function time(seconds: number, exact=false) {
  const units = Math.round(seconds * (exact ? 10 : 1))
  const s = exact ? Math.floor(units/10) : units
  const pad = (x:number) => String(x).padStart(2,'0')
  return [Math.floor(s/3600), Math.floor(s/60)%60, s%60].map(pad).join(':') + (exact ? '.'+units%10 : '')
}

// An interpolated position (score === null) is not an observation.
export function analyseFrames(result: VideoResult) {
  const counts = new Uint32Array(result.frames)
  const scores = new Float32Array(result.frames)
  for (const track of result.tracks) {
    for (const [key, box] of Object.entries(track.boxes)) {
      if (!box || box[4] == null) continue
      const i = Number(key)
      counts[i]++
      scores[i] = Math.max(scores[i],box[4])
    }
  }
  let hits = 0
  let maxCount = 0
  for (const count of counts) {
    if (count) hits++
    maxCount = Math.max(maxCount, count)
  }
  // Choose informative, separated views. The first always represents the single-frame maximum.
  const choices: number[] = []
  const gap = Math.max(1, Math.floor(result.frames/6))
  for (let n=0; n<3; n++) {
    let best = -1
    for (let i=0; i<counts.length; i++) {
      if (!counts[i] || choices.some(j => Math.abs(j-i)<gap)) continue
      if (best<0 || counts[i]>counts[best] || (counts[i]===counts[best] && scores[i]>scores[best])) best=i
    }
    if (best<0) break
    choices.push(best)
  }
  if (!hits) choices.push(Math.floor(result.frames/2))
  return { hits, maxCount, choices, counts }
}

async function capture(file: Blob, data: VideoResult, frames: number[], counts: Uint32Array, signal: AbortSignal) {
  const player = document.createElement('video')
  const url = URL.createObjectURL(file)
  player.muted = player.playsInline = true
  const canvas = document.createElement('canvas')
  const ctx = canvas.getContext('2d')
  const output: Evidence[] = []
  function waitFor(event:string, start:()=>void) {
    return new Promise<void>((resolve,reject)=>{
      const done = () => { cleanup(); resolve() }
      const fail = () => { cleanup(); reject(new Error('无法读取关键帧')) }
      function cleanup() {
        clearTimeout(timer)
        player.removeEventListener(event,done)
        player.removeEventListener('error',fail)
        signal.removeEventListener('abort',fail)
      }
      const timer = window.setTimeout(fail,12000)
      player.addEventListener(event,done)
      player.addEventListener('error',fail)
      signal.addEventListener('abort',fail)
      start()
    })
  }
  try {
    if (!ctx) return output
    await waitFor('loadeddata',()=>{player.src=url})
    const scale = Math.min(1, 1080 / Math.max(player.videoWidth,player.videoHeight))
    canvas.width = Math.round(player.videoWidth*scale)
    canvas.height = Math.round(player.videoHeight*scale)
    const { width:w, height:h } = canvas
    for (const frame of frames) {
      if (signal.aborted) break
      const target = Math.min((frame+.05)/data.fps,player.duration-.001)
      await waitFor('seeked',()=>{player.currentTime=Math.max(0,target)})
      ctx.drawImage(player,0,0,w,h)
      const size = Math.max(13, Math.round(Math.max(w,h)/52))
      ctx.font = 'bold '+size+'px Arial'
      data.tracks.forEach(track=>{
        const box = track.boxes[frame]
        if (!box || box[4] == null) return
        const [x,y,bw,bh] = box as number[]
        const left=x*w, top=y*h, text=buildingLabel(box[4])
        const labelWidth = ctx.measureText(text).width + 12
        const labelX = Math.max(0, Math.min(left, w-labelWidth))
        const labelY = Math.max(0, top < size+7 ? Math.min(top+bh*h, h-size-7) : top-size-7)
        ctx.lineWidth = Math.max(2,size/6)
        ctx.strokeStyle='#ffb21a'
        ctx.strokeRect(left,top,bw*w,bh*h)
        ctx.fillStyle='#160f05d9'
        ctx.fillRect(labelX,labelY,labelWidth,size+7)
        ctx.fillStyle='#ffbf30'
        ctx.fillText(text,labelX+6,labelY+size+1)
      })
      output.push({frame,count:counts[frame],image:canvas.toDataURL('image/jpeg',.86)})
    }
  } catch { /* Keep the full statistical report even if the video decoder stops. */ }
  finally {
    player.removeAttribute('src')
    player.load()
    URL.revokeObjectURL(url)
  }
  return output
}

export async function generateReport(detection: Detection,file: Blob,append:boolean,signal:AbortSignal) {
  const previous = readReport()
  if (previous?.sources.some(s=>s.id===detection.id)) return true
  const {result, ...metadata} = detection
  const {hits,maxCount,choices,counts} = analyseFrames(result)
  const evidence = await capture(file,result,choices,counts,signal)
  if (signal.aborted) return false
  const {fps,model,frames,threshold} = result
  const source: SourceReport = {
    ...metadata, fps, model, frames, threshold, hits, maxCount, evidence,
    tracks:result.tracks.map((t,i)=>({
      id:number(i), start:t.start/fps, end:Math.min((t.end+1)/fps,detection.duration),
      peak:t.peak, best:t.bestFrame/fps, status:reviewStates[0], note:''
    }))
  }
  playback = {detection,file}
  const base = append && previous ? previous : {inspector:'',location:'',date:'',comment:'',sources:[]}
  // A combined report shows a single peak frame per video. Keep only the images shown.
  const sources = [...base.sources,source]
  return saveReport({...base,sources:sources.length === 1 ? sources :
    sources.map(s=>({...s,evidence:s.evidence.slice(0,1)}))})
}

export const sourceHeaders = ['视频文件','时长','分析帧数','检出帧数','检出帧占比','单帧最多','轨迹数']
export const reviewHeaders = ['视频 / 轨迹','出现时段','峰值时刻','峰值置信度','核查状态','核查备注']
export const definition = '检出帧占比指至少检出一个目标的采样帧占全部采样帧的比例，仅含插值框的帧不计入检出帧。多条轨迹可能对应同一建筑，是否违建需人工核查。'

export function reportData(report: Report) {
  const videos = report.sources
  const frames = videos.reduce((sum,v)=>sum+v.frames,0)
  const hits = videos.reduce((sum,v)=>sum+v.hits,0)
  const duration = videos.reduce((sum,v)=>sum+v.duration,0)
  const peak = videos.reduce((best,v)=>best.maxCount>=v.maxCount?best:v)
  const tracks = videos.flatMap((v,i)=>v.tracks.map(t=>({video:i+1,track:t})))
  const pending = tracks.filter(r=>r.track.status==='待核查').length
  const excluded = tracks.filter(r=>r.track.status==='已排除').length
  const checked = tracks.length-pending-excluded
  const coverage = pct(hits/frames)
  const sources = videos.map((v,i)=>[number(i)+'　'+v.name, time(v.duration), String(v.frames),
    String(v.hits), pct(v.hits/v.frames), String(v.maxCount), String(v.tracks.length)])
  const evidence = videos.flatMap((v,i)=>(videos.length===1?v.evidence:v.evidence.slice(0,1))
    .map(e=>({...e,source:v,caption:'视频 '+number(i)+'　'+time(e.frame/v.fps,true)+'　'+e.count+' 个目标'})))
  const methods = [...new Set(videos.map(v=>v.model+'，每秒 '+v.fps+' 帧，轨迹平均置信度下限 '+Math.round(v.threshold*100)+'%'))]
  const common = methods.length === 1 && videos.every(v=>v.dimensions===videos[0].dimensions && v.converted===videos[0].converted)
  const method = common ? videos[0].dimensions+(videos[0].converted?'（转码）':'')+'　'+methods[0] :
    '各视频按检测时的采样频率与置信度阈值分析，详见视频参数。'
  const settings = common ? [] : videos.map((v,i)=>'视频 '+number(i)+'　'+v.dimensions+(v.converted?'（转码）':'')+'　'+v.model+'　'+v.fps+' 帧/秒　阈值 '+Math.round(v.threshold*100)+'%')
  const priority = tracks.filter(r=>r.track.status==='待核查').sort((a,b)=>b.track.peak-a.track.peak)[0]
  const suggestion = priority
    ? '建议先核查视频 '+number(priority.video-1)+' 的 '+priority.track.id+' 号轨迹，峰值画面位于 '+time(priority.track.best,true)+'，请结合现场影像和审批资料确认。'
    : tracks.length ? '全部轨迹已登记核查状态，具体结果见核查明细。' : '当前设置下未检出稳定建筑轨迹，建议复查拍摄范围、清晰度及检测阈值。'
  const conclusion = '共分析 '+videos.length+' 段视频，累计时长 '+time(duration)+'。'+frames+' 个采样帧中有 '+hits+
    ' 帧检出建筑目标，占 '+coverage+'。'+(tracks.length?'共形成 '+tracks.length+' 条轨迹，其中 '+pending+' 条待核查。':'')+suggestion
  const results = [
    ['建筑目标识别',tracks.length?'检出目标':'未检出稳定目标',tracks.length?'视频 '+number(videos.indexOf(peak))+' 单帧最多检出 '+peak.maxCount+' 个目标。':'没有轨迹满足当前筛选条件。'],
    ['人工核查',pending?'待核查':tracks.length?'已登记':'无待核查项','待核查 '+pending+' 条，已核查 '+checked+' 条，已排除 '+excluded+' 条。'],
    ['检出帧占比',coverage,'共有 '+hits+' 个采样帧检出目标，共分析 '+frames+' 帧。'],
    ['视频分析','已完成','共 '+videos.length+' 段视频，累计时长 '+time(duration)+'。']
  ]
  const rows=tracks.map(({video,track:t})=>[number(video-1)+' / '+t.id,time(t.start,true)+' – '+time(t.end,true),
    time(t.best,true),pct(t.peak),t.status,t.note||'—'])
  return {frames,hits,duration,peak:peak.maxCount,tracks,pending,coverage,sources,evidence,method,settings,conclusion,results,rows}
}
