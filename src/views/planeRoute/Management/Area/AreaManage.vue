<template>
  <div class="uavRoutePlanBox">
    <div id="cesiumContainer" ref="cesiumContainerRef"></div>
    <div id="toolTip" ref="tip"></div>
    <aside v-if="showSonComponent && areaStore.is_edit" class="area-drawer command-controls" :class="{closed:!isOpen}">
      <button class="drawer-toggle" :aria-label="isOpen ? '收起三维航线' : '展开三维航线'"
        :aria-expanded="isOpen" @click="isOpen = !isOpen">
        <el-icon><ArrowLeft v-if="isOpen"/><ArrowRight v-else/></el-icon>
      </button>
      <div class="planner-scroll" :inert="!isOpen || undefined">
        <header><h2>三维航线</h2></header>
        <section class="stats" aria-label="航线统计" aria-live="polite">
          <div><span><el-icon><FullScreen/></el-icon>航飞面积</span><strong>{{ surface.toFixed(2) }} <small>m²</small></strong></div>
          <div><span><el-icon><Guide/></el-icon>航线长度</span><strong>{{ distanceKm.toFixed(2) }} <small>km</small></strong></div>
          <div><span><el-icon><Timer/></el-icon>预计用时</span><strong>{{ estimatedSeconds }} <small>s</small></strong></div>
          <div><span><el-icon><Location/></el-icon>航点数量</span><strong>{{ routePoints.length }} <small>个</small></strong></div>
        </section>
        <section class="group">
          <div class="group-heading">
            <h3>航飞区域</h3>
            <button type="button" class="clear" @click="cleanEntity" :disabled="!drawing && !surface">清除</button>
          </div>
          <div class="tools">
            <button type="button" @click="drawing ? finishDrawing() : drawPoly()">
              <el-icon><EditPen/></el-icon>{{ drawing ? '完成绘制' : surface ? '重新绘制' : '绘制范围' }}
            </button>
            <button type="button" class="primary" :disabled="!surface || drawing" @click="beginCalc">开始计算</button>
          </div>
          <p v-if="drawing">单击地图添加顶点，右键或点击「完成绘制」闭合范围。</p>
          <p v-if="usedEllipsoid" role="status">部分顶点未取得地形，已按椭球面定位。需要地形高度时请在加载完成后重绘。</p>
        </section>
        <waypointFlight/>
        <details class="group">
          <summary>航线文件</summary>
          <div class="tools files">
            <button type="button" :disabled="!surface" @click="download3DKMZ(areaStore.area)">下载航线文件</button>
            <minio/>
            <shpTable/>
            <shpKmzMakers/>
            <button type="button" :disabled="!routePoints.length" @click="getModifyRouter(routePoints, flightHeight)">导出模拟 JSON</button>
          </div>
        </details>
      </div>
      <footer class="tools" :inert="!isOpen || undefined">
        <button type="button" :disabled="!routePoints.length" @click="isFly ? stopFlight() : moniFly()">
          <el-icon><VideoPause v-if="isFly"/><VideoPlay v-else/></el-icon>{{ isFly ? '停止模拟' : '模拟飞行' }}
        </button>
        <button type="button" class="primary" @click="areaStore.toggleEdit()">完成编辑</button>
      </footer>
    </aside>
  </div>
</template>
<script setup>
import { computed, onBeforeUnmount, onMounted, ref, watch } from 'vue'
import { satellitePicker } from '@/components/cesiumComponents/satellite'
import * as Cesium from 'cesium'
import { fromDrawing } from '../../inspectionFlight'
import * as turf from '@turf/turf'
import { ElMessage } from 'element-plus'
import { ArrowLeft, ArrowRight, EditPen, FullScreen, Guide, Location, Timer, VideoPause, VideoPlay } from '@element-plus/icons-vue'
import CesiumNavigation from 'cesium-navigation-es6'
import minio from '@/components/minIO/minIO.vue'
import shpTable from '@/components/shp/showShpTable.vue'
import shpKmzMakers from '@/components/shp/downloadKMZFile.vue'
import useCzmAreaStore from '@/store/editOrOnduty/czmArea'
import handleClick from '@/utils/Generator/getKMZ'
import { expandPoints } from '@/utils/routeModel/photographic '
import { getModifyRouter } from '@/utils/routeModel/ModifyModel'
import waypointFlight from './droneRoute/waypointFlight.vue'

const areaStore = useCzmAreaStore()
const cesiumContainerRef = ref(null)
const tip = ref(null)
const isOpen = ref(true)
const showSonComponent = ref(true)
const drawing = ref(false)
const usedEllipsoid = ref(false)
const isFly = ref(false)
const surface = ref(0)
const routePoints = ref([])
const flightHeight = computed(() => areaStore.globalRouteHeight || 100)
const speed = computed(() => areaStore.globalTransitionalSpeed || 5)
const distanceKm = computed(() => routePoints.value.length < 2 ? 0 : turf.length(turf.lineString(routePoints.value)))
const estimatedSeconds = computed(() => Math.ceil(distanceKm.value * 1000 / speed.value))
let viewer, navigation, handler
let finishDrawing = () => {}
let jdArrs = []
let flightVersion = 0
function download3DKMZ(coords) {
  if (!coords.length) return
  handleClick(coords.map(([lon, lat]) => [lon, lat]))
}

onMounted(() => {
  showSonComponent.value = cesiumContainerRef.value.offsetWidth >= 300
  const token = import.meta.env.VITE_CESIUM_TOKEN_2
  if (token) Cesium.Ion.defaultAccessToken = token
  // Keep the globe usable while the optional Ion terrain service loads.
  viewer = new Cesium.Viewer(cesiumContainerRef.value, {
    ...satellitePicker(),
    homeButton: false, navigationHelpButton: false, shouldAnimate: false, animation: false,
    timeline: false, fullscreenButton: false, selectionIndicator: false, infoBox: false
  })
  const picker = viewer.baseLayerPicker.viewModel
  const originalTerrain = picker.selectedTerrain
  if (token) {
    const terrain = Cesium.createWorldTerrain({ requestWaterMask: true, requestVertexNormals: true })
    terrain.readyPromise.then(() => {
      if (!viewer.isDestroyed() && picker.selectedTerrain === originalTerrain && !drawing.value && !surface.value) {
        viewer.terrainProvider = terrain
      }
    }).catch(() => { /* Continue with the default ellipsoid when offline. */ })
  }
  viewer.scene.globe.depthTestAgainstTerrain = true
  viewer.camera.setView({destination:Cesium.Cartesian3.fromDegrees(115.818215, 28.717878, 3000)})
  window.viewer = viewer
  navigation = new CesiumNavigation(viewer, {enableCompass:true, enableZoomControls:true, enableDistanceLegend:true, enableCompassOuterRing:true})
})
onBeforeUnmount(() => {
  flightVersion++
  handler?.destroy()
  navigation?.destroy()
  if (window.viewer === viewer) delete window.viewer
  if (viewer && !viewer.isDestroyed()) viewer.destroy()
})

function stopFlight() {
  flightVersion++
  viewer.trackedEntity = undefined
  viewer.clockViewModel.shouldAnimate = false
  cleanEntityCollection(viewer, "uav")
  removeEntityLikeName(viewer, "uav-tmp-fly")
  isFly.value = false
}
watch([flightHeight, speed], () => {
  if (isFly.value) stopFlight()
})

function cleanEntityCollection(viewer, key) {
  var tmp = viewer.dataSources.getByName(key);
  if (tmp.length > 0) {
    tmp.map((res) => {
      viewer.dataSources.remove(res);
    });
  }
}
function getEntityLikeName(viewer, name) {
  if (name) {
    var entities = viewer.entities.values;
    var findEntities = [];
    for (var i = 0; i < entities.length; i++) {
      var entity = entities[i];
      if (entity.name && entity.name.indexOf(name) !== -1) {
        findEntities.push(entity);
      }
    }
    return findEntities;
  } else {
    return [];
  }
}
// 通过名称删除entity
function removeEntityLikeName(viewer, name) {
  if (name) {
    var cleanEntities = getEntityLikeName(viewer, name);
    // 清除
    cleanEntities.map((res) => {
      viewer.entities.removeById(res.id);
    });
  } else {
    viewer.entities.removeAll();
  }
}
function cleanEntity() {
  handler?.destroy()
  handler = undefined
  drawing.value = false
  usedEllipsoid.value = false
  tip.value.style.display = 'none'
  stopFlight()
  removeEntityLikeName(viewer, 'uav-')
  surface.value = 0
  jdArrs = []
  areaStore.pointList = routePoints.value = []
  areaStore.rectangleCoordinate = []
  areaStore.photographicCoordinate = []
  areaStore.saveAreaToLocal([])
}

function drawPoly() {
  cleanEntity()
  drawing.value = true
  const points = []
  let cursor
  const pick = (pixel, commit = false) => {
    const { camera, scene } = viewer
    const ray = camera.getPickRay(pixel)
    if (!ray) return
    const point = scene.globe.pick(ray, scene)
    // Terrain can briefly be absent or only represented by very coarse tiles.
    // Ignore intersections below Earth's land surface during that transition.
    if (point && (scene.globe.tilesLoaded || Cesium.Cartographic.fromCartesian(point).height >= -500)) return point
    const fallback = camera.pickEllipsoid(pixel, scene.globe.ellipsoid)
    if (commit && fallback) usedEllipsoid.value = true
    return fallback
  }
  // Cesium projects polygon positions onto the ellipsoid in place. Give each
  // primitive its own copies so that clicks keep their actual terrain heights.
  const copy = point => Cesium.Cartesian3.clone(point)
  const preview = () => {
    const positions = points.map(copy)
    if (cursor && !points.some(point => Cesium.Cartesian3.distance(point, cursor) < .2)) positions.push(copy(cursor))
    return positions
  }
  const hierarchy = () => {
    const positions = preview()
    return new Cesium.PolygonHierarchy(positions.length >= 3 ? positions : [])
  }
  const outline = () => {
    const positions = preview()
    if (positions.length >= 3) positions.push(copy(points[0]))
    return positions.length >= 2 ? positions : []
  }
  const boundary = viewer.entities.add({
    name: 'uav-poly',
    polygon: {
      hierarchy:new Cesium.CallbackProperty(hierarchy,false),
      material:Cesium.Color.fromCssColorString('#588bff').withAlpha(.23)
    },
    polyline: {
      positions:new Cesium.CallbackProperty(outline,false),
      clampToGround:true, width:2, material:Cesium.Color.fromCssColorString('#ffbd57')
    }
  })
  handler = new Cesium.ScreenSpaceEventHandler(viewer.scene.canvas)
  handler.setInputAction(({endPosition}) => {
    cursor = pick(endPosition)
    const label = tip.value
    label.style.left = endPosition.x + 10 + 'px'
    label.style.top = endPosition.y - 32 + 'px'
    label.style.display = 'block'
    label.textContent = points.length < 3 ? '单击添加顶点' : '右键完成绘制'
  }, Cesium.ScreenSpaceEventType.MOUSE_MOVE)
  handler.setInputAction(({position}) => {
    const point = pick(position, true)
    if (!point || points.some(other => Cesium.Cartesian3.distance(point,other)<.2)) return
    cursor = undefined
    points.push(copy(point))
    viewer.entities.add({
      name:'uav-vertex', position:point,
      point:{pixelSize:7,color:Cesium.Color.WHITE,outlineWidth:2,outlineColor:Cesium.Color.ROYALBLUE,disableDepthTestDistance:Infinity}
    })
  }, Cesium.ScreenSpaceEventType.LEFT_CLICK)
  finishDrawing = () => {
    if (points.length < 3) return ElMessage.warning('请至少绘制三个顶点')
    const coords = points.map(point => {
      const c = Cesium.Cartographic.fromCartesian(point)
      return [Cesium.Math.toDegrees(c.longitude),Cesium.Math.toDegrees(c.latitude),c.height]
    })
    const ring = coords.map(([lon,lat]) => [lon,lat])
    const polygon = turf.polygon([[...ring,ring[0]]])
    const area = turf.area(polygon)
    if (area < 1 || turf.kinks(polygon).features.length) return ElMessage.warning('请清除后重绘有效的无交叉范围')
    handler = handler.destroy()
    tip.value.style.display = 'none'
    drawing.value = false
    cursor = undefined
    boundary.polygon.hierarchy = hierarchy()
    boundary.polyline.positions = outline()
    surface.value = area
    const vertices = coords.map(([lon,lat,hei]) => ({lon,lat,hei}))
    areaStore.rectangleCoordinate = vertices
    areaStore.photographicCoordinate = expandPoints(vertices, .2)
    areaStore.saveAreaToLocal(coords)
  }
  handler.setInputAction(finishDrawing, Cesium.ScreenSpaceEventType.RIGHT_CLICK)
}

function beginCalc() {
  if (!surface.value) return
  stopFlight()
  removeEntityLikeName(viewer,'uav-tmp')
  areaStore.pointList = routePoints.value = []
  jdArrs = []
  // Use the same local WGS84 planner as the 2D editor. Keep the existing 50 m pass spacing.
  try {
    const route = fromDrawing(areaStore.area, true, flightHeight.value, 50)
    jdArrs = route.map(p => [p.longitude, p.latitude])
  } catch (error) {
    ElMessage.warning(error.message)
    return
  }
  areaStore.pointList = routePoints.value = jdArrs
  jdArrs.forEach(([lon,lat],index) => {
    viewer.entities.add({
      name:'uav-tmp-point', position:Cesium.Cartesian3.fromDegrees(lon,lat),
      label:{
        text:String(index+1),font:'bold 12px Arial',pixelOffset:new Cesium.Cartesian2(0,-11),
        style:Cesium.LabelStyle.FILL_AND_OUTLINE,outlineWidth:3,
        heightReference:Cesium.HeightReference.CLAMP_TO_GROUND,disableDepthTestDistance:Infinity
      }
    })
  })
  viewer.entities.add({
    name:'uav-tmp-line',
    polyline:{
      positions:Cesium.Cartesian3.fromDegreesArray(jdArrs.flat()), width:4,
      material:Cesium.Color.fromCssColorString('#55f5ff'), clampToGround:true
    }
  })
}

function moniFly() {
  if (!jdArrs.length) return
  stopFlight()
  const version = flightVersion
  isFly.value = true
  viewer.clockViewModel.shouldAnimate = true
  const czml = [
    {
      id: "document",
      name: "uav",
      version: "1.0",
      clock: {
        interval: "2022-08-04T10:00:00Z/2022-08-04T15:00:00Z",
        currentTime: "2022-08-04T10:00:00Z",
        range: "LOOP_STOP",
        multiplier: 10,
      },
    },
    {
      id: "path",
      name: "uav-tmp-fly",
      description: "<p> 飞行器</p>",
      availability: "2022-08-04T10:00:00Z/2022-08-04T15:00:00Z",
      path: {
        material: {
          polylineOutline: {
            color: {
              rgba: [89, 232, 235, 255],
            },
            outlineColor: {
              rgba: [192, 192, 192, 255],
            },
            outlineWidth: 5,
          },
        },
        width: 8,
        leadTime: 10,
        // trailTime: 1000,
        resolution: 5,
      },
      billboard: {
        image:
        "data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAGQAAAAzCAYAAABhaa0bAAAAAXNSR0IArs4c6QAADWhJREFUeF7tmAtwVNd5x79z7vvue6VdJFgJSUjClgEDEmDs2Ba2E+zUj7ZUxAkj23Uxbpt4Js04OORRiTh1Ghc3meA0DkmwZzJJJpikSeqZkNjBQuaNeAiMJKrXrnZXK2n12Od933s6VzEemiZFwnayzOzOrFYz95x7/+f/O9/jXATFT0E5gApKTVEMFIEU2CYoAikCKTAHCkxOMUKKQArMgQKTU4yQIpACc6DA5BQjpAikwBwoMDnFCCkCKTAHCkzOdR0hRw92buzq6Xs4J6nsi998Ae7YcB843KUQCNXu+tcdj54tMK/nJOe6ABKJRGo4jn9WUY3VU1MzoCgqhMNRmEhO+LK5TGBwcAQfO/YmVNetgMWLqwknuOKEWNnHPvbhm0tKSijDMIimaUSWZeLxeHA6nbYEQUCiKGLbpUQigdavX28ODAy860dtba2GECJzcvF9HHRdAPn2nr33l/gDvzzYcQidO3cWVEUB09TBdgsBAr+/FJLJBGBMw9r1G4AXXKAoEtna+sB6hbBTNMNYAkLvrjVvWpaAsOH3C2o+n89zHIcpikL9iQQnJyUaBI7SNIxY1iKmaRHOchgOR84gXq9xw4IFWigU0gDAsjn87q7vH7gPEggihMDOnTtRW1vbu3uop6eHZlkW8Tw/uzvt3Wt/Y7HYrJZgMGjZ1/v7+2Hx4sWkoaFBP3PizOof7d//yutvvLFMkvKAgICiKqCpKhimCTYZt8cDHrcPWMEBHl8QgmUh4ncxUFNd1ZUYSzzv97vV5rvuHKUwxxNi8hghl0mIoKu6g2EYHfPUwHhswtvXP1KfTE5awUDQWVEeMIES0rJmSBRCGYoRMjQCmWVBVjVDtYiuMhxWF/lDGctK6qlUysrlcqSlpUW/1uh634AQQux7zX47OjpQc3MzGhgYsNMD5XQ6qWg0h2k6i0zTpLxer+HxeIjL5TLHx8dnYeXzeau8vHw2RVxOMVdmgtbWv9vo8np29fVerFNkCemGDhhTQIgFuqYBx/Hg9ZWAw+kCh9MDvmAluAUgyNSQRRCRVP18KjX9s+9++5XdhOiMyWgCKMQhG2opTTMSAV3quTj8D709vduOHO5gb17ZqKxcvfoAwzhl1UAOhLBM0dQ0hWCaoegU0DhDgzWNMM5ggiVepCXD0GTDAiVQ4Z7JxWKaLMvq5s2bzflktPcEhBBi73J8+vRpZOfkhoYGEg6HqXA4TAMAncjlaJQzBcSzrCB4kZMhRBRF0+1mFbfbrWmaNisWYzyrwzAMy+/3QzKZJG6321RV1ZIkaTY12J/+wehP9v90/0NHDh1EBGEoCQQhk05BLDYCxLJAEB1QUroASgPlkEnPgOhwQFlpCfhLS0hJYCESeI7U1dc9/7etLZ+7fM99+/ZRLS0t5NVXX0WX+qNtsfjol7pPvAkV9Y0Tm1r+5m6C2FJFMssAE9HeAAAU2H8JBoNhiUwMLNEsrVA0JRFkqR4a51RkqPmpbLalZWMKIfSu/rmAmTeQdyLB1oTD4TC2d7OdfiKRCD2j6xwGoJPjKQcGhtVU3aUpSoBxipzH4SQuEQcdDnbMXepN6IohAaEZArrGcpzut5O0YZgURdk7yzBNk6TTaTMUCvmyOeXXw+EYcBxXuf3Z7e7E+CgYqg53rL0dUpMzMD2TBkXOw8zMFDhcPgguCMHIcB9wHAtOpwv8vhKorV9Kqqtr0H0bP6yYpt7XPxjBdTUha9/Pf2vteu6ZRtusr/7b7rZTx95ql6biINPe0Y43Xgt1dHRQshyicrkkFgQWyXIWZzkGlb7jLs+7LE3TiSxrJBBQiZ1y7eahsbHRnC+M2Wo0F2qXxxBC6IGBARsG2BAuXLjAuFwuKilJTC6tOkzNcqqK6jPB9BiaVk4srYwALhMFR1PnW4eWl/hLqRuXVv/qxhXLv+diHb0UD5zIMDLGOIcQsgsstkHwvHu7qqk7UqkMWITAqVNdxLJMtG7dOtj+5achFo0B1gA+tP5OEouOoNDiKnL29Cmk6zpgioYFwXIw1Cxp/NADyK7l0aEeSET7f5dTEdj5HbG8iKuX1OMldXVQXVkFLM8hl9MBI9EovLz3e4AoIf4f3/xqdVNTkz4fj97r2DkDOXr0qFBRUQHj4+N2esLRaJrNg8Ep+SyrSAaPsSUYmuJSDcuva5pPVaRSgeew1+1VMTbWJMaSn3jl5b3oo/fe/S9Ptra+BKKYsSzLlVOMmlQqhSRJ1gN+/9ELF3sgm8lCf/8AOXXqGJLz+RNACPj8paGVjU2Ljh8/AhZtgZNxQtOadaTz0JtoeGgA/P4ScHmDIEtp4FgO3G4v3LDiVpBVHSzThIlkAgYvnoAdX2xvalyxbDIeH7xt3w9/0Do1na7GFOYJwmz5wpCbF10iZimQZWPwgY33fMKyxDG/36W4XEhPpbwKQNhobm6eTUM7d+6Etra22bp3rUX89wHOGQghhOnp6UGGYTDxuEyZpszmLJ0FiVA6pdKmgTiGxgwCwtpdjG5ZDAKacrl81vDAhY+cOH5sO8/x+NY1K6277r77K4OR8RlNlRrGJsaeGEuMgaap0Nd3iVy61BsBi/yKogAoCsGZM2c+Za93+fKVmwSH468mxsceWrZyJW/pFspkUiQej6NUasauQ+AQHeB0+6CybjWITi/QGIGmG5DLTsNYpBdEUYTbbrs9fbyrewfFMqeOvP7T0wcPn2uQcpNBOTvpi/W9vTQpo23nExcrb1q0vGtRWfmbosObWFJTnYuMDPkGhyM4OTGlb2i+49INy+p6TcmyDIOoeUZT/BjrNE3rdroaGhqy7Lpkl5r5gpozEJvkO/XDLuJ4aEhAAGkqEFCpDMMghqaRIHPY6wWwi7FheInuM0k5RaGTJ8+FRsfGLtI0i/KSBLKUBRtCLp+DWDQKuWx2NyHmefsZHE1H93x/z8HGxka43KUxDGO3yYJhGGJr66N/Xeqgv+5xOsAp8DCelkEBBsYnJiCTSQPPi7Cosha8vgVgAgWKpkNmehSiQ2/baRaql9wECGO7KzvDscwZ09BBAT73uae2vNDc3Dz2sS2P/yKSHrj383//hU/GoyO9GFP5VauWwXdf+eHLFy9cqK9ZsjTylw/d/89LllafT45nb9FMS1EVPcVSKM9RjMKInMKLJE+brJrPy7rKGVqFxzPbcc0l/c0LyB/Kj+9A+l+XrtwV3d3djsFIZNVbnYc7+/97GElSDiaTE6BreiOAnZ4ZUFVmcHCwK3+5W7NP0PZhbWZmZvbAxjAMtiyLNU3G2d19YtPrv/nt8z6fZxyreTI40F9OMAWWYYJqGJCTZCCIBoZhwSIITEyDaRFIxMNAUTTwvAB2U8fxIvj8gVlIgCjD5XT1V1WGlHA0UsMLvOeJz3zSI8di0oYNGwx7cavW3D7gdAhLlq9YnRsdn/r8Fz/75EvxlOG3a56iaZYb0aauG8RZ4SJKOu2kscjY905nMqYAilpfX5+prq5WrlZj3jOQqz3g0qVLpaMocv+5A+G9fX2XUDw++uBrv/jxf9nz2tvb8dq1axn7f7tttn/Ly8sZQRBonufZWGzSpVN6GQNUIJ+Taru7z6w/ceLMR/sunGa+8PSnuzhf8DUmE3ukdyha+9CGtbBrz4/J8bNvozUNS2D/651AMRxULlwIJgFit9aMQS06cvbIqP2cppUr2kzDbM9p1mzLDJiCpqa1JJPNIgAaKIqafROgmwRuvGHpZw/85w+eGRmbKF2z/i5TcJU/e+BnL+282tqv5foHDqSrq0sEgVl+4e1z9/WdD2+rqao67BACW7dsuS/b09PD2KdySZJoURTtd04MIQKrqjKHeGBnF0RbDmRSUonTOTk5Ocm/8I0XT6enUwsS44lzq1etjIzG4g+Oj0YQTeFfHz11+l6G4Z68c82KbQPxKbCICVPTUyCITnB5fP803N/b+cdM2rbtGc/wSN/XyspC95w8figtyxKwPA8VlTWcU3RUMQwSa+tuRDM5gyxaclN7+6cf/vK1GH61OR84EEII1dPTIwSDQbTr37/1tKwYX7J0LbR799fGOjo6cDAYxG63m7LTEkVR2O647N2sKIppn0NUVdXtMTa4ZDKJt+/YOVhVVVE22N+POJqAlJ75jd/rGjlw6OgTV1vs/3f9yac+c/NYPPGpRCz64smTh7svj+3s7Ay07Xhma3h0okZ0ucVbb7n94+vXrm5/fOtj1yeQK03YtOnhplVN6/ZG48mz33nxuUevaBT+2Mb4P13Klke3xaV8fqGl5mBFfc1rbx059lTH8ePh9wJjrnM/0trquMnjab1n7dKuv3jkqa65zpvPuA88Qn5fzFeee/7Z4Uji6e9/5+vCfIReHvv41n+Mnz55dOFjDzYfvr/l4Y/X3XxL7FruU6hz/uRA7EI+OjpK7dmz55pOwM3N7fT2R3yRnPNw5ebNr87rxV2hQrhS158cyPVgyp9TYxHIn9P9P/DsIpAikAJzoMDkFCOkCKTAHCgwOcUIKQIpMAcKTE4xQopACsyBApNTjJAikAJzoMDkFCOkCKTAHCgwOcUIKQIpMAcKTE4xQopACsyBApNTjJAikAJzoMDk/A+Ze0WOw5ldTgAAAABJRU5ErkJggg==",
        scale: 1.5,
        eyeOffset: {
          cartesian: [0.0, 0.0, -10.0],
        },
      },
      position: {
        epoch: "2022-08-04T10:00:00Z",
        cartographicDegrees: [],
      },
    },
  ];
  var tmp = [];
  var timesArr = [];
  var timeTmp = 0;
  const ground = areaStore.area[0]?.[2] || 0
  const height = ground + flightHeight.value
  const v = speed.value; // 飞行速度
  var yc = 2; // 重复飞行延迟时间 秒
  // 手动插值
  timesArr.push(0);
  tmp.push(0);
  tmp.push(jdArrs[0][0]);
  tmp.push(jdArrs[0][1]);
  tmp.push(height);
  for (var i = 0; i < jdArrs.length; i++) {
    var times = 0;
    if (i < jdArrs.length - 1) {
      var from = turf.point(jdArrs[i]);
      var to = turf.point(jdArrs[i + 1]);
      var options = { units: "kilometers" };
      var distance = turf.distance(from, to, options);
      times = (distance * 1000) / v;
      timeTmp += times;
      timesArr.push(timeTmp);
      tmp.push(timeTmp);
      tmp.push(jdArrs[i + 1][0]);
      tmp.push(jdArrs[i + 1][1]);
      tmp.push(height);
    }
  }
  // 动态配置CZML
  // 动画结束时间
  var tmpsss = new Date(
    new Date(czml[0].clock.currentTime).getTime() +
    (timesArr[timesArr.length - 1] + yc) * 1000
  ).toISOString();

  var str = czml[0].clock.currentTime + "/" + tmpsss;
  czml[0].clock.interval = str;
  czml[1].availability = str;
  czml[1].path.trailTime = timesArr[2] ?? timesArr[1];
  czml[1].position.cartographicDegrees = tmp;

  // 加载CZML
  const dataSource = Cesium.CzmlDataSource.load(czml);
  // 加载同步扫描椎体
  dataSource
    .then(function (dataSource) {
      if (version !== flightVersion || viewer.isDestroyed()) return
      viewer.dataSources.add(dataSource)
      viewer.clock.currentTime = dataSource.clock.startTime.clone()
      var entity = dataSource.entities.getById("path");
      entity.viewFrom = new Cesium.Cartesian3(0.0, -1000.0, 1500.0);
      viewer.trackedEntity = entity;
      var cylinderEntitys = addFrustum({
        length: flightHeight.value,
        topRadius: 0.0,
        bottomRadius: flightHeight.value / 2,
        color: Cesium.Color.GAINSBORO.withAlpha(0.5),
      });
      var property = new Cesium.SampledPositionProperty();
      for (var ind = 0; ind < timesArr.length; ind++) {
        var time = Cesium.JulianDate.addSeconds(
          viewer.clock.currentTime,
          timesArr[ind],
          new Cesium.JulianDate()
        );
        var position = entity.position.getValue(time);
        if (position) {
          var cartographic =
            Cesium.Ellipsoid.WGS84.cartesianToCartographic(position);
          var lat = Cesium.Math.toDegrees(cartographic.latitude);
          var lng = Cesium.Math.toDegrees(cartographic.longitude);
          var hei = cartographic.height - flightHeight.value / 2;
          property.addSample(
            time,
            Cesium.Cartesian3.fromDegrees(lng, lat, hei)
          );
        }
      }
      cylinderEntitys.position = property;
    })
    .catch(function (error) {
      if (version !== flightVersion) return
      stopFlight()
      ElMessage.error('模拟飞行加载失败')
      console.error(error)
    });
}
// 创建视锥体
function addFrustum(option) {
  return viewer.entities.add({
    name: "uav-tmp-fly-wxsimple",
    position: Cesium.Cartesian3.fromDegrees(114.0, 36.0, 200000.0),
    cylinder: {
      slices: option.slices,
      length: option.length,
      topRadius: option.topRadius,
      bottomRadius: option.bottomRadius,
      material: option.color,
    },
  });
}
</script>

<style scoped>
.uavRoutePlanBox, #cesiumContainer { width:100%; height:100%; position:relative; }
#toolTip { display:none; pointer-events:none; position:absolute; background:var(--command-panel-glass); color:#fff; padding:5px 9px; font:13px/1.5 "Microsoft YaHei UI",sans-serif; border-radius:5px; z-index:5; }
.area-drawer {
  --blue:var(--command-accent); --subtle:var(--command-muted); --card:var(--command-raised); --panel:var(--command-panel);
  --el-color-primary:var(--blue); --el-fill-color-blank:var(--panel); --el-bg-color:var(--panel);
  --el-border-color:var(--command-border); --el-border-color-light:var(--command-border); --el-text-color-placeholder:var(--command-muted);
  --el-fill-color-light:var(--command-raised); --el-fill-color:var(--command-border);
  position:absolute; z-index:10; left:0; top:0; bottom:0; width:min(360px,calc(100% - 36px));
  box-sizing:border-box; display:flex; flex-direction:column; background:var(--panel); color:var(--command-text);
  border-radius:0 12px 12px 0; box-shadow:3px 0 22px #080d1855;
  font:14px/1.5 "Microsoft YaHei UI","PingFang SC",sans-serif; font-variant-numeric:tabular-nums;
  transition:transform .18s ease;
}
.area-drawer.closed { transform:translateX(-100%); }
.drawer-toggle { position:absolute; top:calc(50% - 24px); left:100%; width:24px; height:48px; background:var(--panel); color:var(--subtle); border:0; border-radius:0 8px 8px 0; cursor:pointer; }
.planner-scroll { flex:1; min-height:0; overflow-y:auto; overscroll-behavior:contain; padding:16px; scrollbar-width:thin; scrollbar-color:var(--command-accent) var(--command-panel); }
h2 { text-align:center; margin:0 0 16px; font-size:18px; font-weight:700; }
.stats,.tools { display:grid; grid-template-columns:repeat(2,minmax(0,1fr)); gap:10px; }
.stats { margin-bottom:16px; }
.stats>div { background:var(--card); border-radius:var(--command-radius); padding:10px 2px; display:grid; justify-items:center; gap:4px; }
.stats span { color:var(--subtle); font-size:13px; display:flex; align-items:center; gap:6px; }
.stats .el-icon { font-size:16px; color:var(--command-accent); }
.stats strong { font-size:17px; font-weight:600; }
.stats small { font-size:13px; font-weight:500; }
.group { background:var(--card); border-radius:var(--command-radius); margin-bottom:14px; padding:14px; }
.group-heading { display:flex; align-items:center; justify-content:space-between; margin-bottom:10px; }
h3,summary { margin:0; font-size:14px; font-weight:600; }
summary { cursor:pointer; }
.clear { padding:0; border:0; background:none; color:var(--command-danger); cursor:pointer; font:inherit; }
.group p { color:var(--subtle); margin:10px 0 0; font-size:12px; }
.tools button,.tools :deep(.lBut),.files :deep(.el-button) {
  box-sizing:border-box; width:100% !important; margin:0 !important; left:0 !important; min-height:34px;
  padding:5px 4px; border:1px solid var(--command-border); background:var(--command-panel); border-radius:5px; color:var(--command-text);
  display:flex; justify-content:center; align-items:center; gap:5px; font:inherit; cursor:pointer;
}
.tools .primary { color:var(--command-accent-ink); background:var(--command-accent); border-color:var(--command-accent); }
.tools button:hover:not(:disabled),.files :deep(button:hover:not(:disabled)) { color:var(--command-accent); border-color:var(--command-accent-hover); background:var(--command-accent-soft); }
.area-drawer :deep(button:disabled) { opacity:.54; cursor:not-allowed; }
.files { margin-top:12px; font-size:13px; }
.files :deep(.shp) { grid-column:1/-1; display:grid; grid-template-columns:repeat(2,minmax(0,1fr)); gap:10px; }
.files :deep(.showShp) { position:static; }
.files :deep(.el-upload) { display:block; }
.files :deep(.el-dialog) { max-width:94vw; }
footer { flex:none; border-top:1px solid var(--command-border); padding:13px 16px; }
footer.tools button { min-height:38px; }
@media(max-height:670px) {
  .planner-scroll { padding:12px; }
  .stats>div { padding:6px 2px; }
  h2,.stats,.group { margin-bottom:10px; }
  footer { padding:9px 12px; }
}
</style>
