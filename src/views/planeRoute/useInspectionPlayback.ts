import { computed, onBeforeUnmount, ref } from 'vue'

export interface Track {
  start: number
  end: number
  peak: number
  bestFrame: number
  boxes: Partial<Record<string, (number | null)[]>>
}
export interface InspectionRecord {
  model: string
  fps: number
  frames: number
  tracks: Track[]
}

export const clock = (s: number) => Math.floor(s / 60).toString().padStart(2,'0') + ':' + Math.floor(s % 60).toString().padStart(2,'0')
export const number = (n: number) => String(n + 1).padStart(2,'0')

// Only actual detections have a score. Interpolated frames have geometry alone.
export function buildingLabel(score: number | null | undefined) {
  return score == null ? 'building · 补帧' : 'building ' + score.toFixed(2)
}

export function useInspectionPlayback(record: () => InspectionRecord | undefined) {
  const video = ref<HTMLVideoElement>()
  const playing = ref(false)
  const ready = ref(false)
  const failed = ref(false)
  const overlay = ref(true)
  const at = ref(0)
  const selected = ref(-1)
  let timer = 0

  const boxes = computed(() => {
    const data = record()
    if (!data) return []
    const exact = Math.min(data.frames - 1, at.value * data.fps)
    const frame = Math.floor(exact)
    return data.tracks.flatMap((track, id) => {
      const entry = track.boxes[frame]
      if (!entry) return []
      // Interpolate geometry between adjacent observations, never between different tracks.
      const next = track.boxes[frame + 1] || entry
      const [x,y,w,h] = [0,1,2,3].map(i => entry[i]! + (next[i]! - entry[i]!) * (exact - frame))
      return [{ id, label: buildingLabel(entry[4]), inset: y < .12, end: x > .5, gap: entry[4] == null, style: { left:x*100+'%', top:y*100+'%', width:w*100+'%', height:h*100+'%' } }]
    })
  })

  function sync() {
    if (video.value) at.value = video.value.currentTime
  }
  function tick() {
    sync()
    if (playing.value) timer = requestAnimationFrame(tick)
  }
  function onPlay() {
    selected.value = -1
    playing.value = true
    cancelAnimationFrame(timer)
    tick()
  }
  function onPause() {
    playing.value = false
    cancelAnimationFrame(timer)
    sync()
  }
  function seek(seconds: number) {
    if (!video.value) return
    selected.value = -1
    video.value.currentTime = seconds
    sync()
  }
  async function play() {
    if (!video.value) return
    try { await video.value.play() } catch { onPause() }
  }
  function toggle() {
    if (playing.value) video.value?.pause()
    else {
      if (video.value?.ended) seek(0)
      play()
    }
  }
  function locate(id:number) {
    video.value?.pause()
    const data = record()
    if (!data) return
    seek((data.tracks[id].bestFrame + .05) / data.fps)
    overlay.value = true
    selected.value = id
  }
  onBeforeUnmount(() => {
    cancelAnimationFrame(timer)
    video.value?.pause()
  })

  return { video, playing, ready, failed, overlay, at, selected, boxes, sync, onPlay, onPause, seek, play, toggle, locate }
}
