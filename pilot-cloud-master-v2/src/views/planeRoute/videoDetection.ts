import type { InspectionRecord } from './useInspectionPlayback'

export interface VideoResult extends InspectionRecord {
  threshold: number
  elapsedMs: number
  scales: number[]
}
export const host = 'http://127.0.0.1:8092'
const api = host + '/inspection'
export const offline = '请双击项目目录中的 start-video-inspection.cmd 启动本机视频检测服务'
export async function serviceInfo() {
  const response = await fetch(api + '/health', { signal: AbortSignal.timeout(6000) })
  const info = await response.json()
  if (!response.ok || !info.video) throw new Error(offline)
  return info as { model: string, device: string }
}

export async function convertVideo(file: Blob, signal: AbortSignal) {
  const response = await fetch(api + '/video/convert', {
    method: 'POST', headers: { 'Content-Type': 'application/octet-stream' }, body: file, signal
  })
  if (!response.ok) throw new Error((await response.json()).error || '无法转码')
  return response.blob()
}

// A single streaming request keeps each result tied to the submitted file.
// On cancellation closing the request also stops the server's progress stream.
export function detectVideo(file: Blob, fps: number, confidence: number, signal: AbortSignal,
    progress: (label: string, percent: number) => void): Promise<VideoResult> {
  return new Promise((resolve, reject) => {
    const request = new XMLHttpRequest()
    const abort = () => request.abort()
    let offset = 0
    let result: VideoResult | undefined
    let failure = ''
    request.open('POST', api + '/video?fps=' + fps + '&confidence=' + confidence)
    request.setRequestHeader('Content-Type', 'application/octet-stream')
    signal.addEventListener('abort', abort, { once: true })
    request.onloadend = () => signal.removeEventListener('abort', abort)
    request.upload.onprogress = e => {
      if (e.lengthComputable) progress('读取视频', Math.round(100 * e.loaded / e.total))
    }
    request.upload.onload = () => progress('正在解码', 0)
    const consume = () => {
      if (request.status !== 200) return
      const text = request.responseText
      let end: number
      while ((end = text.indexOf('\n', offset)) >= 0) {
        const event = JSON.parse(text.substring(offset, end))
        offset = end + 1
        if (event.type === 'result') result = event
        else if (event.type === 'error') failure = event.error
        else if (event.type === 'progress') {
          progress('检测中　' + event.frames + ' / ' + event.total + ' 帧',
            Math.min(99, Math.round(100 * event.frames / event.total)))
        }
      }
    }
    request.onprogress = () => {
      try { consume() } catch { failure = '无法解析视频检测进度' }
    }
    request.onload = () => {
      try {
        consume()
        if (request.status !== 200) failure = JSON.parse(request.responseText).error
        if (result && !failure) return resolve(result)
      } catch { failure = '视频检测服务返回了无效数据' }
      reject(new Error(failure || '检测中断，请重新检测'))
    }
    request.onerror = () => reject(new Error('无法连接视频检测服务。' + offline))
    request.onabort = () => reject(new DOMException('已取消', 'AbortError'))
    request.send(file)
  })
}
