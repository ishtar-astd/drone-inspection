import test from 'node:test'
import assert from 'node:assert/strict'
import { analyseFrames, reportData, time } from '../src/views/FlightReport/videoReport.ts'

import { buildingLabel } from '../src/views/planeRoute/useInspectionPlayback.ts'

test('检测框按本帧置信度显示两位小数，补帧不显示分数', () => {
  assert.equal(buildingLabel(.773), 'building 0.77')
  assert.equal(buildingLabel(.4), 'building 0.40')
  assert.equal(buildingLabel(0), 'building 0.00')
  assert.equal(buildingLabel(null), 'building · 补帧')
})

const observation = score => [0.1,0.2,0.2,0.2,score]
test('同一帧只计一次检出，峰值按实际目标数统计，不计补帧',()=>{
  const data = analyseFrames({frames:10,tracks:[
    {boxes:{0:observation(.85),1:observation(null),2:observation(.7)}},
    {boxes:{2:observation(.64),3:observation(.68)}}
  ]})
  assert.equal(data.hits,3)
  assert.equal(data.maxCount,2)
  assert.equal(data.choices[0],2)
  assert.deepEqual([...data.counts].slice(0,4),[1,0,2,1])
})

const source = {name:'示例.mp4', duration:10, frames:100,hits:0,maxCount:0,
  tracks:[],evidence:[],model:'YOLOv12',fps:10,threshold:.4}
test('未检出时不生成待核查项，保留视频统计',()=>{
  const data = reportData({sources:[source]})
  assert.equal(data.coverage,'0.0%')
  assert.equal(data.pending,0)
  assert.equal(data.peak,0)
  assert.match(data.conclusion,/未检出/)
  assert.equal(analyseFrames(source).choices.length,1)
})

test('合并报告按总帧数加权，单帧峰值取最大值，先核查尚未处理的轨迹',()=>{
  const track = {id:'01',start:0,end:1,best:.4,peak:.9,note:'已复查',status:'已核查'}
  const data = reportData({sources:[
    {...source,hits:90,maxCount:1,tracks:[track]},
    {...source,frames:300,hits:30,maxCount:2,tracks:[
      {...track,peak:.75,status:'已排除'},
      {...track,id:'02',peak:.6,status:'待核查',note:''}
    ]}
  ]})
  assert.equal(data.coverage,'30.0%')
  assert.equal(data.peak,2)
  assert.equal(data.pending,1)
  assert.equal(data.rows[0][5],'已复查')
  assert.match(data.conclusion,/视频 02 的 02 号/)
  assert.equal(time(3600.45,true),'01:00:00.5')
})
