import { metresPerPixel, plan, validate } from '../../../inspection-demo/planner.ts'

export type Waypoint = { longitude: number, latitude: number, height: number }
export type Flight = {
  points: Waypoint[]
  speed: number
  name: string
}

export function checkedPoints(points: Waypoint[]) {
  if (!Array.isArray(points) || points.length < 2 || points.length > 3000 ||
      points.some(p => !p || ![p.longitude, p.latitude, p.height].every(Number.isFinite) ||
        Math.abs(p.longitude)>180 || Math.abs(p.latitude)>90 || p.height<0 || p.height>10000)) {
    throw new Error('请使用包含 2 至 3000 个有效航点的模拟航线')
  }
  return points.map(({ longitude, latitude, height }) => ({ longitude, latitude, height }))
}

// ArcGIS supplies WGS84 after projection. Use a local tangent plane for short
// residential blocks, and keep a hand-drawn polyline in its original order.
export function fromDrawing(coords: number[][], polygon: boolean, height = 100, spacing = 35) {
  if (!coords?.length) throw new Error('请先绘制巡检区或航线')
  if (!polygon) return checkedPoints(coords.map(([longitude,latitude]) => ({ longitude, latitude, height })))
  const [lon, lat] = coords[0]
  const ky = 111320 / metresPerPixel, kx = ky*Math.cos(lat*Math.PI/180)
  const ring = coords.map(([x,y]) => ({ x: (x-lon)*kx, y: (lat-y)*ky }))
  if (ring[ring.length-1]?.x === 0 && ring[ring.length-1]?.y === 0) ring.pop()
  if (ring.length>200 || ring.some(p => !Number.isFinite(p.x+p.y) ||
      Math.max(Math.abs(p.x),Math.abs(p.y))*metresPerPixel>10000)) throw new Error('请缩小范围或简化边界')
  const error = validate(ring)
  if (error) throw new Error(error)
  return checkedPoints(plan(ring,spacing).map(p => ({longitude: lon+p.x/kx, latitude: lat-p.y/ky, height})))
}

// In-memory hand-off only. Refreshing the page must not replay an old flight.
let pending: Flight | undefined
export function queueFlight(points: Waypoint[]) {
  pending = { points:checkedPoints(points), speed:8, name:'住宅区航拍示意图' }
}
export function takeFlight() {
  const next = pending
  pending = undefined
  return next
}
