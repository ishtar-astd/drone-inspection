import district from './district.png'
import saved from './sample-prediction.json'

export interface Finding {
  title: string
  x: number
  y: number
  width: number
  height: number
  source: '手动' | '算法'
  confidence?: number
}
export interface Media {
  name: string
  url: string
  kind: 'photo' | 'sample'
  file?: File
  findings: Finding[]
  prediction?: { model: string, threshold: number, cached: boolean, elapsedMs?: number }
}
export const example: Media = {
  name: '住宅区航拍示意图',
  kind: 'sample',
  url: district,
  findings: [],
}
export function openMedia(file: File): Media | undefined {
  if (!file.size || !/\.(jpe?g|png|webp)$/i.test(file.name) || file.size > 32*1024*1024) return
  return { name: file.name, url: URL.createObjectURL(file), kind: 'photo', file, findings: [] }
}
export function clock(seconds: number) {
  return [Math.floor(seconds / 60), Math.floor(seconds % 60)].map(v => String(v).padStart(2,'0')).join(':')
}

const api = 'http://127.0.0.1:8092/inspection'
export async function checkModel() {
  try {
    const response = await fetch(api + '/health', { signal: AbortSignal.timeout(4000) })
    return response.ok && (await response.json()).model === saved.model
  } catch { return false }
}

type ResponseData = typeof saved & { elapsedMs?: number }
export async function detect(photo: Media, threshold: number, signal: AbortSignal) {
  const body = photo.file ?? await (await fetch(district, { signal })).blob()
  let data: ResponseData
  let cached = false
  let response: Response | undefined
  try {
    response = await fetch(api + '/detect', {
      method: 'POST', body, signal,
      headers: { 'X-Inspection-Confidence': String(threshold), 'Content-Type': body.type || 'image/jpeg' },
    })
  } catch {
    if (signal.aborted) throw new Error('检测超时，请重试')
  }
  if (response?.ok) {
    data = await response.json()
  } else if (!response && photo.kind === 'sample' && threshold === saved.threshold) {
    data = saved
    cached = true
  } else {
    const detail = await response?.json().catch(() => null)
    throw new Error(detail?.error || '检测服务未连接，请运行 start-inspection.cmd 后重试')
  }
  if (data.model !== saved.model || !Array.isArray(data.findings)) throw new Error('模型返回格式不符')
  const findings = data.findings.map((item): Finding => {
    if (item.label !== 'building' || ![item.x,item.y,item.width,item.height,item.confidence].every(
      value => Number.isFinite(value) && value >= 0 && value <= 1)) throw new Error('检测框数据无效')
    return { ...item, source:'算法', title:'待核查建筑' }
  })
  return { findings, prediction: { model:data.model, threshold, cached, elapsedMs:data.elapsedMs } }
}
