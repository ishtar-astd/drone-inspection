import test from 'node:test'
import assert from 'node:assert/strict'
import { along, area, distance, length, plan, sample, validate } from './planner.ts'
import { fromDrawing, queueFlight, takeFlight } from '../src/views/planeRoute/inspectionFlight.ts'


test('二维规划保留折线，闭合建筑巡检区转换为范围内的往返航线', () => {
  const a = [115.821,28.721], b = [115.824,28.721], c = [115.824,28.723], d = [115.821,28.723]
  const line = fromDrawing([a,b,c], false, 70)
  assert.deepEqual(line.map(p => [p.longitude, p.latitude, p.height]), [[...a,70],[...b,70],[...c,70]])
  const path = fromDrawing([a,b,c,d,a], true, 70)
  assert(path.length >= 4)
  for (const p of path) {
    assert(p.longitude >= a[0] && p.longitude <= b[0] && p.latitude >= a[1] && p.latitude <= d[1])
    assert.equal(p.height, 70)
  }
  assert.throws(() => fromDrawing([a,c,b,d,a], true))
  assert.throws(() => fromDrawing([[115,28],[115,91]], false))
  queueFlight(path)
  assert.deepEqual(takeFlight().points, path)
  assert.equal(takeFlight(), undefined)
})

const polygon = pairs => pairs.map(([x,y]) => ({ x,y }))
test('面积和往返航线使用同一示意比例', () => {
  const rectangle = polygon([[0,0],[300,0],[300,100],[0,100]])
  assert.ok(Math.abs(area(rectangle) - 4800) < 1e-8)
  const path = plan(rectangle, 10)
  assert.equal(path.length, 8)
  for (let i = 0; i < path.length; i += 2) {
    assert.equal(path[i].y, path[i+1].y)
    assert.equal(path[i].x < path[i+1].x, i % 4 === 0)
  }
  assert.ok(length(plan(sample,15)) > length(plan(sample,45)))
})

test('拒绝自交、过小和未完成的范围', () => {
  for (const points of [[], [[2,3],[20,80]], [[0,0],[90,80],[0,80],[90,0]], [[0,0],[5,0],[5,5]]]) {
    const region = polygon(points)
    assert.ok(validate(region))
    assert.deepEqual(plan(region,20),[])
  }
})

test('凹形范围的航段不能穿过缺口', () => {
  const region = polygon([[0,0],[300,0],[300,220],[210,220],[210,60],[90,60],[90,220],[0,220]])
  for (const p of [region,region.slice().reverse()]) {
    const path = plan(p,11)
    assert.ok(path.length > 10)
    for (let i = 1; i < path.length; i++) {
      const a = path[i-1], b = path[i]
      for (let step = 0; step <= 20; step++) {
        const x = a.x+(b.x-a.x)*step/20, y = a.y+(b.y-a.y)*step/20
        assert.ok(y <= 60.001 || x <= 90.001 || x >= 209.999)
      }
    }
  }
})

test('模拟飞行按照航程插值', () => {
  const path = plan(sample,35)
  const half = along(path,0.5)
  assert.ok(Math.abs(length(half) - length(path)/2) < 1e-6)
  assert.ok(distance(along(path,1).at(-1),path.at(-1)) < 1e-6)
})
