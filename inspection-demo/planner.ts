// Coordinates belong to the offline illustration. They are never converted to GPS.
export type Point = { x: number, y: number }
export const metresPerPixel = 0.4
export const size = { width: 1536, height: 1024 }
export const sample: Point[] = [
  { x: 420, y: 315 }, { x: 949, y: 226 }, { x: 1036, y: 313 },
  { x: 1093, y: 645 }, { x: 509, y: 749 },
]
export const distance = (a: Point, b: Point) => Math.hypot(b.x - a.x, b.y - a.y)
export const interpolate = (a: Point, b: Point, k: number) =>
  ({ x: a.x + k * (b.x - a.x), y: a.y + k * (b.y - a.y) })
const side = (a: Point, b: Point, c: Point) =>
  (b.x - a.x) * (c.y - a.y) - (c.x - a.x) * (b.y - a.y)

function intersects(a: Point, b: Point, c: Point, d: Point) {
  return Math.max(a.x, b.x) >= Math.min(c.x, d.x) && Math.max(c.x, d.x) >= Math.min(a.x, b.x)
    && Math.max(a.y, b.y) >= Math.min(c.y, d.y) && Math.max(c.y, d.y) >= Math.min(a.y, b.y)
    && side(a,b,c) * side(a,b,d) <= 0 && side(c,d,a) * side(c,d,b) <= 0
}

export function area(poly: Point[]) {
  return Math.abs(poly.reduce((sum, p, i) => sum + side({ x: 0, y: 0 }, p, poly[(i + 1) % poly.length]), 0))
    * metresPerPixel ** 2 / 2
}

export function validate(poly: Point[]) {
  const n = poly.length
  if (n < 3) return '请至少标出 3 个顶点'
  for (let i = 0; i < n; i++) {
    const a = poly[i], b = poly[(i + 1) % n]
    if (distance(a, b) < 3) return '相邻顶点过近，请调整位置'
    for (let j = i + 2; j < n; j++) {
      if (i === 0 && j === n - 1) continue
      if (intersects(a, b, poly[j], poly[(j + 1) % n])) return '边界不能交叉，请调整顶点'
    }
  }
  return area(poly) < 20 ? '范围过小，请扩大巡检范围' : ''
}

function rotate(p: Point, angle: number): Point {
  const c = Math.cos(angle), s = Math.sin(angle)
  return { x: p.x * c - p.y * s, y: p.x * s + p.y * c }
}

export function length(points: Point[]) {
  return points.reduce((sum, p, i) => i ? sum + distance(points[i-1], p) : 0, 0)
}

export function along(route: Point[], fraction: number) {
  let left = length(route) * fraction
  const trail = route.slice(0, 1)
  for (let i = 1; i < route.length; i++) {
    const segment = distance(route[i-1], route[i])
    if (left < segment) {
      trail.push(interpolate(route[i-1], route[i], left / segment))
      break
    }
    trail.push(route[i])
    left -= segment
  }
  return trail
}

// A concave boundary may split a sweep into several parts. If a straight
// connection would leave the polygon, follow the shorter boundary between cuts.
type Cut = Point & { edge: number }
function boundary(poly: Point[], a: Cut, b: Cut) {
  const path: Point[] = [a]
  for (let i = a.edge; i !== b.edge; i = (i + 1) % poly.length) {
    path.push(poly[(i + 1) % poly.length])
  }
  return path.concat(b)
}

function link(poly: Point[], a: Cut, b: Cut): Point[] {
  if (a.edge === b.edge) return []
  const mid = interpolate(a, b, 0.5)
  let inside = false, crosses = false
  poly.forEach((p, i) => {
    const q = poly[(i + 1) % poly.length]
    if ((p.y > mid.y) !== (q.y > mid.y) && mid.x < p.x + (mid.y - p.y) * (q.x - p.x) / (q.y - p.y)) {
      inside = !inside
    }
    if (i !== a.edge && i !== b.edge && intersects(p, q, a, b)) crosses = true
  })
  if (inside && !crosses) return []
  const forward = boundary(poly, a, b), backward = boundary(poly, b, a).reverse()
  return (length(forward) < length(backward) ? forward : backward).slice(1, -1)
}

export function plan(poly: Point[], spacing: number) {
  if (validate(poly) || !Number.isFinite(spacing) || spacing < 1) return []
  let angle = 0, longest = 0
  poly.forEach((p, i) => {
    const q = poly[(i + 1) % poly.length]
    if (distance(p, q) <= longest) return
    longest = distance(p, q)
    angle = Math.atan2(q.y - p.y, q.x - p.x)
    if (Math.cos(angle) < 0) angle += Math.PI
  })
  const local = poly.map(p => rotate(p, -angle))
  const turns = poly.map((p, i) => side(p, poly[(i+1)%poly.length], poly[(i+2)%poly.length]))
  const convex = turns.every(n => n >= 0) || turns.every(n => n <= 0)
  const ys = local.map(p => p.y)
  const top = Math.min(...ys), span = Math.max(...ys) - top
  const rows = Math.max(1, Math.ceil(span * metresPerPixel / spacing))
  const path: Point[] = []
  let prev: Cut | undefined
  for (let row = 0; row < rows; row++) {
    const y = top + span * (row + 0.5) / rows
    const cuts: Cut[] = []
    local.forEach((p, edge) => {
      const q = local[(edge + 1) % local.length]
      if ((p.y > y) !== (q.y > y)) cuts.push({ x: p.x + (y - p.y) * (q.x - p.x) / (q.y - p.y), y, edge })
    })
    cuts.sort((a, b) => (a.x - b.x) * (row % 2 ? -1 : 1))
    for (let i = 0; i < cuts.length; i += 2) {
      const a = cuts[i], b = cuts[i + 1]
      if (!b || distance(a, b) < 0.001) continue
      if (convex) {
        // Leave a visible turning margin inside a convex survey area.
        const inset = Math.min(0.15, span / rows / distance(a,b) * 0.4)
        path.push(interpolate(a,b,inset), interpolate(b,a,inset))
      } else {
        if (prev) path.push(...link(local, prev, a))
        path.push(a, b)
      }
      prev = b
    }
  }
  return path.map(p => rotate(p, angle))
}
