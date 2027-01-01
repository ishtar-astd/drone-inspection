<template>
  <!-- 无人机视频流 -->
  <!-- <stream></stream> -->
  <div id="cesiumContainer" ref="cesiumContainerRef"></div>
  <div class="JSONbox command-controls" v-if="showSonComponent && (inspection || fixedLineStore.is_edit)">
    <header><el-icon><Guide/></el-icon>模拟飞行</header>
    <div class="flight-tools">
      <div class="lineFile">
      <form id="form">
        <label for="submitFile">
          <div class="lBut"><span>导入 JSON</span></div>
        </label>
        <input id="submitFile" type="file" style="display: none" @change="handleFileChange" />
      </form>
      <el-button @click="ChangeLine()">修改飞行航线</el-button>
    </div>
    <div class="file">
      <downloadRoute/>
      <minio></minio>
    </div>
    <shpTable/>
    <shpKmzMakers></shpKmzMakers>
    <template v-if="activeFlight">
      <div class="lineFile native-buttons">
        <InspectionPhotos @pick="pause"/>
        <el-button type="primary" :disabled="flightError" @click="togglePlay">{{ waiting ? '立即起飞' : playing ? '暂停飞行' : ended ? '重新起飞' : '继续飞行' }}</el-button>
      </div>
      <div class="lineFile native-buttons">
        <el-button @click="emit('plan')">返回规划</el-button>
        <el-button v-if="ended || flightError" type="primary" @click="viewVideo">
          {{ flightError ? '预览巡检视频' : '回看巡检视频' }}
        </el-button>
        <span v-else class="flight-progress">飞行进度 {{ progress }}%</span>
      </div>
    </template>
    <template v-else>
      <el-button type="primary" @click="fixedLineStore.toggleEdit()">完成文件选择</el-button>
      <el-button  @click="inspectRoute">进入违建巡检</el-button>
    </template>
    <ul :class="{ 'flight-coordinates': activeFlight }">
      <li>
        航线起点坐标：{{ activeFlight ? coord(activeFlight.points[0]) : BeautedStart }}
      </li>
      <li>
        航线终点坐标：{{ activeFlight ? coord(activeFlight.points[activeFlight.points.length-1]) : BeautedEnd }}
      </li>
    </ul>
    </div>
  </div>
  <el-dialog v-model="completionOpen" title="模拟飞行完毕" class="flight-completion command-dialog"
    width="min(380px, 92vw)" align-center append-to-body
    :show-close="false" :close-on-click-modal="false" :close-on-press-escape="false">
    已到达最后一个航点，确认后播放巡检视频。
    <template #footer>
      <el-button type="primary" @click="viewVideo">确认</el-button>
    </template>
  </el-dialog>
</template>
<script setup>
import { onMounted, ref, shallowRef, onBeforeUnmount } from "vue";
import { checkedPoints } from '../inspectionFlight'
import InspectionPhotos from '../InspectionPhotos.vue'
import { createViewer, plotInspection } from './inspectionScene'
import * as Cesium from "cesium";
import flightJSON from "./MyPlane.json";
import { ElMessage } from "element-plus";
// import stream from '../LiveStream/liveStream.vue'// 直播组件
import flvStream from '../LiveStream/rtmp_flv.vue'
import minio from '../../../components/minIO/minIO.vue'// minio组件
import downloadRoute from '../../../components/pilotRoute/LmakeSavePilotRoute.vue'// 下载航线组件
// cesium 罗盘插件导入
import CesiumNavigation from 'cesium-navigation-es6'
import shpTable from '../../../components/shp/showShpTable124.vue'// shp文件属性表组件
import { Guide } from '@element-plus/icons-vue'
import useFixedLineStore from "@/store/editOrOnduty/fixedLine"
import shpKmzMakers from '@/components/shp/downloadKMZFile124.vue'

const fixedLineStore = useFixedLineStore()
// function DownloadLine() {
const viewer = shallowRef(null);
const props = defineProps({ inspection: Object })
const emit = defineEmits(['view','position','plan'])
const activeFlight = shallowRef(props.inspection)
const playing = ref(false)
const waiting = ref(false)
const ended = ref(false)
const flightError = ref(false)
const completionOpen = ref(false)
const progress = ref(0)
let navigation, startTimer, unsubscribe
const coord = p => p.longitude.toFixed(5) + ', ' + p.latitude.toFixed(5)

function pause() {
  clearTimeout(startTimer)
  waiting.value = false
  if (viewer.value) viewer.value.clock.shouldAnimate = false
}
function viewVideo() {
  if (!ended.value && !flightError.value) return
  completionOpen.value = false
  pause()
  emit('view')
}
function togglePlay() {
  clearTimeout(startTimer)
  waiting.value = false
  const { clock } = viewer.value
  if (ended.value) {
    clock.currentTime = clock.startTime.clone()
    ended.value = false
    progress.value = 0
  }
  clock.shouldAnimate = !clock.shouldAnimate
}
function inspectRoute() {
  try {
    const points = checkedPoints(jsonData.value ?? flightData.value)
    activeFlight.value = { points, speed:8 }
    fly(activeFlight.value)
  } catch (e) { ElMessage.warning(e.message) }
}
function fly(flight) {
  const map = viewer.value
  clearTimeout(startTimer)
  unsubscribe?.()
  map.trackedEntity = undefined
  map.entities.removeAll()
  ended.value = false
  completionOpen.value = false
  progress.value = 0
  map.clock.shouldAnimate = false
  let lastPosition = -1
  unsubscribe = plotInspection(map, flight, (seconds, done, running, position, percent) => {
    // Cesium continues to tick while clamped at the final waypoint.
    const justFinished = done && !ended.value
    playing.value = running
    ended.value = done
    progress.value = percent
    if (position && (justFinished || Math.floor(seconds*5) !== lastPosition)) {
      lastPosition = Math.floor(seconds*5)
      const geo = Cesium.Cartographic.fromCartesian(position)
      emit('position', {
        lon:Cesium.Math.toDegrees(geo.longitude).toFixed(7), lat:Cesium.Math.toDegrees(geo.latitude).toFixed(7),
        altitude:Math.round(geo.height), speed:done ? 0 : flight.speed,
        pitch:Cesium.Math.toDegrees(map.camera.pitch).toFixed(1),
        roll:Cesium.Math.toDegrees(Cesium.Math.negativePiToPi(map.camera.roll)).toFixed(1),
        yaw:Cesium.Math.toDegrees(Cesium.Math.negativePiToPi(map.camera.heading)).toFixed(1),
      })
    }
    if (justFinished) {
      pause()
      completionOpen.value = true
    }
  })
  // Give the online imagery a chance to resolve before starting the camera sequence.
  waiting.value = true
  const readyAt = performance.now()
  function launchWhenReady() {
    if (map.clock.shouldAnimate) {
      waiting.value = false
      return
    }
    if (!map.scene.globe.tilesLoaded && performance.now()-readyAt < 6000) {
      startTimer = setTimeout(launchWhenReady, 250)
      return
    }
    waiting.value = false
    map.clock.shouldAnimate = true
    ElMessage.success('模拟起飞，正在按规划航线飞行')
  }
  startTimer = setTimeout(launchWhenReady, 1200)
}

const flightData = ref(null)
flightData.value = flightJSON;
// 存储临时json数据
const jsonData = ref(null);
const startPoint = ref(null);
const endPoint = ref(null);
// 处理后的起始点数据
const BeautedStart = ref(null);
const BeautedEnd = ref(null);
console.log('jsonData',jsonData);
// 设 positionProperty 和 airplaneEntity 已经在组件的顶级作用域中声明
let positionProperty = new Cesium.SampledPositionProperty();
let airplaneEntity;
// 文件修改方法
function handleFileChange(event) {
  const file = event.target.files[0];
  if (file && file.type.match('application/json')) {
    const reader = new FileReader();
    reader.onload = (e) => {
      try {
        jsonData.value = JSON.parse(e.target.result);
        ElMessage.success('JSON 文件解析成功!');
        console.log('jsonData',jsonData._rawValue);
        // 起始点
        startPoint.value = jsonData._rawValue[0];
        // 终点
        endPoint.value = jsonData._rawValue[jsonData._rawValue.length - 1];
        // 处理后的起始点数据
        // parseFloat 函数解析一个参数（必要时先转换为字符串）并返回一个浮点数。字符串转换成数字
        BeautedStart.value = Object.values(startPoint._rawValue ).map(num => parseFloat(num.toFixed(5)))
        BeautedEnd.value = Object.values(endPoint._rawValue ).map(num => parseFloat(num.toFixed(5)))
      } catch (error) {
        console.error('解析 JSON 时出错:', error);
        ElMessage.error('解析 JSON 时出错!');
      }
    };
    reader.readAsText(file);
  }
}
// 修改航线
function ChangeLine() {
  if (!viewer.value) {
    console.error("Cesium viewer is not initialized.");
    return;
  }
  if(jsonData.value === null){
    ElMessage.error("请先选择 JSON 文件");
    return;
  }
  if (activeFlight.value) return inspectRoute()
  // 清除旧的飞机模型和轨迹点
  if (airplaneEntity) {
    viewer.value.entities.remove(airplaneEntity);
  }
  viewer.value.entities.removeAll(); // 移除所有其他实体

  const timeStepInSeconds = 30;

  // 设置起点时间
  const time = new Date("2024-10-25T23:10:00Z");
  const start = Cesium.JulianDate.fromDate(time);
  let totalSeconds = 0;
  // 生成新的飞行路径，添加新的飞行路径点
  for (let i = 0; i < jsonData._rawValue.length; i++) {
    const dataPoint = jsonData._rawValue[i];
    console.log('dataPoint',dataPoint);
    const sampleTime = Cesium.JulianDate.addSeconds(start,  i * timeStepInSeconds, new Cesium.JulianDate());
    const position = Cesium.Cartesian3.fromDegrees(dataPoint.longitude, dataPoint.latitude, dataPoint.height);
    // 添加轨迹点
    positionProperty.addSample(sampleTime, position);
    // 添加轨迹点
    viewer.value.entities.add({
      position: position,
      point: {
        pixelSize: 10,
        color: Cesium.Color.YELLOW,
      },
    });

    // 更新总时间
    totalSeconds += timeStepInSeconds;
  }

  // 设置终点时间
  const stop = Cesium.JulianDate.addSeconds(start, totalSeconds, new Cesium.JulianDate());

  // 重新创建飞机模型
  airplaneEntity = viewer.value.entities.add({
    availability: new Cesium.TimeIntervalCollection([{
      start: start.clone(),
      stop: stop.clone(),
    }]),
    position: positionProperty,
    model: {
      uri: "/static/DJIGTFB/scene.gltf",
      // uri: "/public/static/CesiumDrone.glb",
    },
    orientation: new Cesium.VelocityOrientationProperty(positionProperty),
    path: {
      width: 3,
      material: Cesium.Color.AQUA,
    },
  });

  // 更新时间轴和时钟
  viewer.value.clock.startTime = start.clone();
  viewer.value.clock.stopTime = stop.clone();
  viewer.value.clock.currentTime = start.clone();
  viewer.value.timeline.zoomTo(start, stop);

  // 设置追踪和播放
  viewer.value.trackedEntity = airplaneEntity;
  viewer.value.clock.multiplier = 5
  viewer.value.clock.shouldAnimate = true;

  ElMessage.success("航线修改成功");
}
// 设置cesium的token
Cesium.Ion.defaultAccessToken =
  (import.meta.env.VITE_CESIUM_TOKEN_3 || '');

// 根据cesium组件变换选择是否显示基于cesium的操作组件
const cesiumContainerRef = ref(null)
const showSonComponent = ref(true)

onMounted(() => {
  if (props.inspection) {
    try {
      viewer.value = createViewer(cesiumContainerRef.value)
      navigation = new CesiumNavigation(viewer.value, {})
      fly(props.inspection)
    } catch (error) {
      flightError.value = true
      ElMessage.warning('三维场景加载失败，可点击“预览巡检视频”查看影像')
      console.error(error)
    }
    return
  }
  // 组件隐藏
  if(cesiumContainerRef.value){
    if(cesiumContainerRef.value.offsetWidth<500){
      showSonComponent.value = false
      console.log("变成false");
    }
    else{
      showSonComponent.value = true
      console.log("变成true");
    }
  }
  console.log("三维场景");
  // Without an ion token, keep satellite imagery and flight playback available.
  if (import.meta.env.MODE === 'inspection' || !import.meta.env.VITE_CESIUM_TOKEN_3?.trim()) {
    viewer.value = createViewer(cesiumContainerRef.value)
  } else {
    viewer.value = new Cesium.Viewer(cesiumContainerRef.value, {
      terrainProvider: Cesium.createWorldTerrain({
        requestWaterMask: true,
        requestVertexNormals: true,
      }),
      fullscreenButton: false,
      homeButton: false,
      navigationHelpButton: false,
    })
    viewer.value.scene.primitives.add(Cesium.createOsmBuildings())
  }

  // 设置样本属性，将轨迹点添加至样本属性
  // JulianDate儒略日，天文学家专门用于计算时间的一种数学表示方法
  // 起点时间是在公元前4713年1月1日，终点时间是在公元前4713年1月1日，时间间隔是1秒
  const positionProperty = new Cesium.SampledPositionProperty();
  // 时间的间隔
  const timeStepInSeconds = 30;
  const totalSeconds = (flightData._rawValue.length - 1) * timeStepInSeconds;
  // 设置起点时间
  const time = new Date("2020-03-09T23:10:00Z");
  const start = Cesium.JulianDate.fromDate(time);
  // 设置终点时间
  const stop = Cesium.JulianDate.addSeconds(
    start,
    totalSeconds,
    new Cesium.JulianDate()
  );

  viewer.value.clock.startTime = start.clone();
  viewer.value.clock.stopTime = stop.clone();
  viewer.value.clock.currentTime = start.clone();
  // 设置进度条，从哪里开始到哪里结束
  viewer.value.timeline.zoomTo(start, stop);

  var options = {}
  // 用于启用或禁用罗盘。true是启用罗盘，false是禁用罗盘。默认值为true。如果将选项设置为false，则罗盘将不会添加到地图中。
  options.enableCompass= true;
  // 用于启用或禁用缩放控件。true是启用，false是禁用。默认值为true。如果将选项设置为false，则缩放控件 将不会添加到地图中。
  options.enableZoomControls= true;
  // 用于启用或禁用距离图例。true是启用，false是禁用。默认值为true。如果将选项设置为false，距离图例将不会添加到地图中。
  options.enableDistanceLegend= true;
  // 用于启用或禁用指南针外环。true是启用，false是禁用。默认值为true。如果将选项设置为false，则该环将可见但无效。
  options.enableCompassOuterRing= true;
  navigation = new CesiumNavigation(viewer.value, options);

  for (let i = 0; i < flightData._rawValue.length; i++) {
    const dataPoint = flightData._rawValue[i];
    // 采样时间
    const time = Cesium.JulianDate.addSeconds(
      start,
      i * timeStepInSeconds,
      new Cesium.JulianDate()
    );
    // 计算当前的3D坐标
    const position = Cesium.Cartesian3.fromDegrees(
      dataPoint.longitude,
      dataPoint.latitude,
      dataPoint.height
    );

    // 添加轨迹采样点
    positionProperty.addSample(time, position);

    // 添加物体点
    viewer.value.entities.add({
      position: position,
      point: {
        pixelSize: 10,
        color: new Cesium.Color(0.7, 0.8, 0, 0.7),
      },
    });
  }

  // 创建一个调整初始朝向的旋转矩阵
  const initialRotation = Cesium.Matrix4.fromRotationTranslation(
    Cesium.Quaternion.fromHeadingPitchRoll(new Cesium.HeadingPitchRoll(
      // 根据模型实际情况调整偏航角，可能需要多次尝试
      Cesium.Math.toRadians(180), 
      Cesium.Math.toRadians(0),
      Cesium.Math.toRadians(0)
    )),
    Cesium.Cartesian3.ZERO
  );


  // 创建绿色的大点作为飞机
  const airplaneEntity = viewer.value.entities.add({
    availability: new Cesium.TimeIntervalCollection([
      new Cesium.TimeInterval({
        start: start,
        stop: stop,
      }),
    ]),
    position: positionProperty,
    model: {
      uri: "/static/DJIGTFB/last.glb",
      // uri: "/public/static/CesiumDrone.glb",
      scale: 0.5,
      // 应用初始旋转矩阵


    },
    orientation: new Cesium.VelocityOrientationProperty(positionProperty),
    // 绘制轨迹线
    path: new Cesium.PathGraphics({
      width: 3,
    }),
  });

  // 设置相机追踪运动物体
  viewer.value.trackedEntity = airplaneEntity;

  // 设置时间速率
  viewer.value.clock.multiplier = 5;

  // 设置自动播放
  // viewer.clock.shouldAnimate = true;
  startTimer = setTimeout(() => {
    viewer.value.clock.shouldAnimate = true;
  }, 5000);
});
onBeforeUnmount(() => {
  clearTimeout(startTimer)
  unsubscribe?.()
  navigation?.destroy()
  if (viewer.value && !viewer.value.isDestroyed()) viewer.value.destroy()
})
</script>

<style>
.el-dialog.flight-completion {
  --el-dialog-bg-color: var(--command-panel);
  --el-text-color-primary: var(--command-text);
  --el-text-color-regular: var(--command-muted);
  padding: 24px;
  border: 1px solid var(--command-border);
  border-radius: 10px;
}
.flight-completion .el-dialog__header { padding:0 0 12px; }
.flight-completion .el-dialog__title {
  border-left: 3px solid var(--command-accent);
  padding-left: 10px;
  font-weight: 600;
}
.flight-completion .el-dialog__body { padding:0; line-height:1.7; }
.flight-completion .el-dialog__footer { padding:20px 0 0; }
.flight-completion .el-button { min-width:86px; }
</style>
<style scoped>
#cesiumContainer { width:100%; height:100%; }
.JSONbox {
  position:absolute; top:14px; left:14px; width:min(302px,calc(100% - 28px)); z-index:10;
  max-height:calc(100% - 90px); overflow:auto; scrollbar-width:thin;
  background:var(--command-panel-glass); backdrop-filter:blur(12px);
  color:var(--command-text); border-radius:var(--command-radius); border:1px solid var(--command-border);
  box-shadow:0 8px 21px #0413223d; font-size:14px;
}
header { display:flex; align-items:center; gap:8px; font-size:16px; font-weight:600; padding:14px; border-bottom:1px solid var(--command-border); }
header .el-icon { color:var(--command-accent); }
.flight-tools { display:grid; gap:9px; padding:14px; }
.lineFile,.file,.flight-tools :deep(.shp) { display:grid; grid-template-columns:repeat(2,minmax(0,1fr)); gap:8px; margin:0; }
.flight-tools :deep(.el-upload) { display:block; width:100%; }
.flight-tools :deep(.fileUpload),.flight-tools :deep(.showShp) { min-width:0; }
.flight-tools :deep(.showShp) { position:static; }
.flight-tools :deep(.el-button),.flight-tools :deep(.lBut) {
  margin:0 !important; width:100% !important; left:0 !important; min-width:0;
  height:34px; padding:4px; font-size:13px; border-radius:var(--command-radius);
}
.flight-tools :deep(.lBut),.flight-tools :deep(.file .el-button),.flight-tools :deep(.shp .el-button) {
  display:flex; justify-content:center; align-items:center;
  background:var(--command-raised); border:1px solid var(--command-border); color:var(--command-text); cursor:pointer;
}
.flight-tools :deep(.el-button:enabled:hover),.flight-tools :deep(.lBut:hover) {
  border-color:var(--command-accent); background:var(--command-accent-soft); color:var(--command-accent);
}
.flight-tools :deep(.el-dialog .el-button) { width:auto !important; padding:0 14px; }
.flight-progress { color:var(--command-accent); font-size:13px; line-height:34px; text-align:center; }
ul { list-style:none; margin:2px 0 0; padding:10px 0 0; border-top:1px solid var(--command-border);
  font:12px/1.8 "Microsoft YaHei UI",sans-serif; color:var(--command-muted); overflow-wrap:anywhere; }
@media(max-width:600px) { .JSONbox { top:46px; max-height:50%; } }
</style>
