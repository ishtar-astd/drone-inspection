<script setup>
import { onMounted, onBeforeUnmount, ref } from 'vue'
import { satellitePicker } from '@/components/cesiumComponents/satellite'
import * as Cesium from 'cesium'
import CesiumNavigation from 'cesium-navigation-es6'
import { MapLocation, Aim, ArrowDown } from '@element-plus/icons-vue'
import LatLng from '@/components/cesiumComponents/BigLatLon.vue'
import forbiddenArea from '@/assets/json/ncBand.json'
import bufferArea from '@/assets/json/ncBuffer.json'
import clearArea from '@/assets/json/ncLimitHeight.json'

const layers = [
  { name: '禁飞区', color: '#ff5349', data: forbiddenArea },
  { name: '机场缓冲区', color: '#ff9f28', data: bufferArea },
  { name: '限高区 · 120 m', color: '#ffe155', data: clearArea },
]
const visible = ref(layers.map(() => true))
const expanded = ref(true)
const container = ref()
const entities = []
let viewer
let navigation

function locate() {
  viewer.camera.flyTo({
    destination: Cesium.Cartesian3.fromDegrees(115.821287, 28.718228, 3000),
    orientation: { heading: 0, pitch: -Math.PI / 2, roll: 0 },
    duration: 0.5,
  })
}

onMounted(() => {
  Cesium.Ion.defaultAccessToken = import.meta.env.VITE_CESIUM_TOKEN || ''
  viewer = new Cesium.Viewer(container.value, {
    ...satellitePicker(),
    geocoder: true, homeButton: false, sceneModePicker: true, baseLayerPicker: true,
    navigationHelpButton: false, animation: false, timeline: false, fullscreenButton: false,
    selectionIndicator: false, infoBox: false,
  })
  window.viewer = viewer
  locate()
  navigation = new CesiumNavigation(viewer, {
    enableCompass: true, enableZoomControls: true, enableDistanceLegend: true, enableCompassOuterRing: true,
  })
  for (const layer of layers) {
    const ring = layer.data.features[0].geometry.coordinates[0]
    entities.push(viewer.entities.add({
      name: layer.name,
      show: visible.value[entities.length],
      polygon: {
        hierarchy: ring.map(([lng, lat]) => Cesium.Cartesian3.fromDegrees(lng, lat)),
        material: Cesium.Color.fromCssColorString(layer.color).withAlpha(0.28),
        outline: true,
        outlineColor: Cesium.Color.fromCssColorString(layer.color),
        height: 0,
      },
    }))
  }
})
onBeforeUnmount(() => {
  navigation?.destroy()
  if (window.viewer === viewer) delete window.viewer
  if (viewer && !viewer.isDestroyed()) viewer.destroy()
})
</script>

<template>
  <div class="airspace-map">
    <div ref="container" class="globe"></div>
    <LatLng />
    <aside class="airspace-panel command-controls">
      <button type="button" class="panel-trigger" @click="expanded = !expanded" :aria-expanded="expanded">
        <el-icon><MapLocation/></el-icon>空域图层
        <el-icon :class="{ folded: !expanded }"><ArrowDown/></el-icon>
      </button>
      <section v-show="expanded">
        <label v-for="(layer, i) in layers" :key="layer.name">
          <i :style="{ background:layer.color }"></i>
          {{ layer.name }}
          <input type="checkbox" v-model="visible[i]" @change="entities[i].show = visible[i]">
        </label>
        <el-button :icon="Aim" @click="locate">返回初始视角</el-button>
        <small>仅显示项目内置的空域数据</small>
      </section>
    </aside>
  </div>
</template>

<style scoped>
.airspace-map,.globe { position:relative; width:100%; height:100%; overflow:hidden; }
.airspace-panel {
  position:absolute; z-index:5; top:18px; left:18px; width:236px; max-width:calc(100vw - 94px);
  border:1px solid var(--command-border); border-radius:var(--command-radius);
  background:var(--command-panel-glass); color:var(--command-text); backdrop-filter:blur(12px);
  box-shadow:0 8px 30px #02162140; font-size:14px;
}
.panel-trigger,label { display:flex; width:100%; align-items:center; gap:10px; cursor:pointer; }
.panel-trigger { color:inherit; background:transparent; font-size:16px; font-weight:600; border:0; padding:15px; }
.panel-trigger .el-icon { color:var(--command-accent); }
.panel-trigger .el-icon:last-child, input { margin-left:auto; }
.folded { transform:rotate(-90deg); }
section { padding:4px 15px 14px; border-top:1px solid var(--command-border); }
label { min-height:41px; }
i { width:11px; height:11px; border-radius:2px; }
input { width:16px; height:16px; cursor:pointer; accent-color:var(--command-accent); }
.el-button { width:100%; margin-top:6px; }
small { display:block; font-size:12px; color:var(--command-muted); margin-top:13px; }
@media(max-width:640px) { .airspace-panel { left:8px; top:53px; width:210px; } }
</style>
