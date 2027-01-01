<script setup>
import { computed, onMounted, onUnmounted, ref, watch } from 'vue'
import * as Cesium from 'cesium'
import DronePanel from './dronePanel.vue'
import ActionPanel from './pointSettingPanel/actionPanel.vue'
import useKmlPointListStore from '@/store/pointFromKml/kmlPointList'
import useActionPanelStore from '@/store/pointFromKml/panel/actionPanel'
import { createViewer } from '@/views/planeRoute/FixedLine/inspectionScene'

const store = useKmlPointListStore()
const actions = useActionPanelStore()
const container = ref()
const failed = ref(false)
let viewer
let handler

// Browser history isolates each preview and preserves the source on a reload.
const source = JSON.parse(window.history.state?.preview || 'null')
const valid = source?.points?.length >= 2
store.$reset()
actions.isSetting = false
if (valid) {
  store.routeName = source.name
  store.pointFromKmlList = source.points.map(([lon, lat]) => [lon, lat])
  store.heights = source.points.map(([, , height]) => height ?? 100)
}

const selected = computed(() => store.pointFromKmlList[store.selectedId])

function draw(fit = false) {
  const positions = store.pointFromKmlList.map(([lon, lat], i) =>
    Cesium.Cartesian3.fromDegrees(lon, lat, store.heights[i]))
  viewer.entities.removeAll()
  viewer.entities.add({
    polyline: {
      positions, width: 4, arcType: Cesium.ArcType.NONE,
      material: new Cesium.PolylineOutlineMaterialProperty({
        color: Cesium.Color.CYAN, outlineColor: Cesium.Color.BLACK.withAlpha(0.6), outlineWidth: 1
      })
    }
  })
  positions.forEach((position, index) => {
    const active = store.selectedId === index
    viewer.entities.add({
      id: 'point-' + index, position,
      point: {
        pixelSize: active ? 14 : 9, color: active ? Cesium.Color.ORANGE : Cesium.Color.DEEPSKYBLUE,
        outlineColor: Cesium.Color.WHITE, outlineWidth: 2
      },
      label: {
        show: active || positions.length < 40 || index === 0 || index === positions.length - 1,
        text: String(index + 1), font: 'bold 14px sans-serif', showBackground: true,
        pixelOffset: new Cesium.Cartesian2(0, -21)
      }
    })
  })
  if (fit) {
    const bounds = Cesium.BoundingSphere.fromPoints(positions)
    viewer.camera.viewBoundingSphere(bounds, new Cesium.HeadingPitchRange(0, -Math.PI / 2,
      Math.max(bounds.radius * 3.6, 260)))
    viewer.camera.lookAtTransform(Cesium.Matrix4.IDENTITY)
  }
}

onMounted(() => {
  if (!valid) return
  try {
    viewer = createViewer(container.value, false)
    draw(true)
    handler = new Cesium.ScreenSpaceEventHandler(viewer.scene.canvas)
    handler.setInputAction(({position}) => {
      const match = /^point-(\d+)$/.exec(viewer.scene.pick(position)?.id?.id || '')
      store.selectedId = match ? Number(match[1]) : -1
    }, Cesium.ScreenSpaceEventType.LEFT_CLICK)
  } catch {
    failed.value = true
  }
})
watch(() => [store.pointFromKmlList, store.heights, store.selectedId], () => {
  if (viewer && !failed.value) draw()
}, { deep:true })
onUnmounted(() => {
  handler?.destroy()
  viewer?.destroy()
})
</script>

<template>
  <main v-if="valid" class="route-preview">
    <section>
      <div ref="container" class="globe"/>
      <p class="legend" v-if="failed">三维地图加载失败，请检查 WebGL 支持。</p>
      <div v-else-if="selected" class="legend command-controls">
        <strong>航点 {{ store.selectedId + 1 }}</strong>
        <span>{{ selected[0].toFixed(6) }}°，{{ selected[1].toFixed(6) }}° · {{ store.heights[store.selectedId] }} m</span>
        <el-button size="small" @click="actions.index = store.selectedId; actions.isSetting = true">航点动作编辑</el-button>
      </div>
      <p v-else class="legend">单击航点查看坐标和高度</p>
    </section>
    <DronePanel/>
    <el-dialog class="command-dialog" v-model="actions.isSetting" title="航点动作" width="min(400px,94vw)" destroy-on-close>
      <ActionPanel/>
    </el-dialog>
  </main>
  <main v-else class="command-view">
    <p>请先选择要预览的航线。</p>
    <RouterLink to="/lineAreaManage/line">返回历史航线管理</RouterLink>
  </main>
</template>

<style scoped>
.route-preview { display:grid; grid-template-columns:minmax(0,1fr) 330px; height:100dvh; background:var(--command-background); }
section { position:relative; min-height:0; }
.globe { position:absolute; inset:0; }
.legend {
  position:absolute; top:16px; left:16px; display:flex; align-items:center; flex-wrap:wrap; gap:10px;
  background:var(--command-panel-glass); padding:10px; border-radius:6px; color:var(--command-text);
  max-width:calc(100% - 32px); font-size:14px;
}
@media(max-width:780px) {
  .route-preview { grid-template-columns:1fr; grid-template-rows:45dvh 55dvh; }
}
</style>
