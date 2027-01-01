import { shallowRef } from 'vue'
import type { Waypoint } from './inspectionFlight'

// Retain the selected photos and latest sketch across the two original routes only.
export const photos = shallowRef<File[]>([])
export const sketch = shallowRef<{ polygon: boolean, coords: number[][] }>()
export const points = shallowRef<Waypoint[]>([])
export const inspectionQuery = { inspection: '1' }
export function clearInspection() {
  photos.value = []
  sketch.value = undefined
  points.value = []
}
