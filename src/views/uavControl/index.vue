
<script setup>
import { onMounted, ref,onUnmounted } from "vue";
import * as Cesium from "cesium";
import { ElMessage } from "element-plus";
import back from '@/components/BackArrow/BackArrow.vue'
// echarts组件导入
import score from './echarts/score.vue'// 分数仪表盘
import tem from './echarts/temperature.vue'// 温度仪表盘
import gauge from "./echarts/gaugeDrone.vue"// 无人机仪表盘
import bar from "./echarts/barometric.vue"// 气压仪表盘
// 无人机控制组件导入
import MyKeyBoard from './controlKeyboard/conKey.vue'
// 无人机位置信息显示
// import latlng from '@/components/cesiumComponents/ShowLatLon.vue'
// cesium 罗盘插件导入
import CesiumNavigation from 'cesium-navigation-es6'

// viewer挂载到全局
var viewer = ref(null);
 
// 设置cesium的token
Cesium.Ion.defaultAccessToken =  (import.meta.env.VITE_CESIUM_TOKEN || '');
onMounted(() => {
  viewer.value = new Cesium.Viewer("cesiumContainer", {
    imageryProvider: new Cesium.ArcGisMapServerImageryProvider({
      url:
        'https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer'
    }),
    terrainProvider: new Cesium.createWorldTerrain({
      requestWaterMask: true,
      requestVertexNormals: true,
      willReadFrequently: true,
    }),
    geocoder: true,
    homeButton: true,
    sceneModePicker: true,
    baseLayerPicker: true,
    navigationHelpButton: true,
    shouldAnimate: true,
    animation: true,
    timeline: true,
    fullscreenButton: true,
    vrButton: true,
    // 关闭点选出现的提示框
    selectionIndicator: false,
    infoBox: false,
  });
  viewer.value._cesiumWidget._creditContainer.style.display = "none";
  viewer.value.camera.flyTo({
    destination: Cesium.Cartesian3.fromDegrees(115.821287,28.718228, 3000), //目标点坐标
    orientation: {
      heading: Cesium.Math.toRadians(0.0),// 左右方向
      pitch: Cesium.Math.toRadians(-90.0),// 上下方向
      roll: Cesium.Math.toRadians(0.0),// // 镜头（屏幕）到定位目标点（实体）的距离
    },
    duration: 0 // 飞行时间
  })
  window.viewer = viewer.value;
  var options = {}
  // 用于启用或禁用罗盘。true是启用罗盘，false是禁用罗盘。默认值为true。如果将选项设置为false，则罗盘将不会添加到地图中。
  options.enableCompass= true;
  // 用于启用或禁用缩放控件。true是启用，false是禁用。默认值为true。如果将选项设置为false，则缩放控件 将不会添加到地图中。
  options.enableZoomControls= true;
  // 用于启用或禁用距离图例。true是启用，false是禁用。默认值为true。如果将选项设置为false，距离图例将不会添加到地图中。
  options.enableDistanceLegend= true;
  // 用于启用或禁用指南针外环。true是启用，false是禁用。默认值为true。如果将选项设置为false，则该环将可见但无效。
  console.log(options)
  options.enableCompassOuterRing= true;
  new CesiumNavigation(viewer.value, options);
 
});
onUnmounted(() => {
  viewer.value.destroy();
});
</script>
<template>
  <!-- <latlng/> -->
  <div class="board">
    <MyKeyBoard/>
  </div>
  <back />
  <!-- 分数组件 -->
  <div class="score">
    <score />
  </div>
  <!-- 温度组件 -->
  <div class="tem">
    <tem />
  </div>
  <!-- 气压组件 -->
  <div class="bar">
    <bar />
  </div>
  <!-- 无人机仪表盘 -->
  <div class="gauge">
    <gauge/>
  </div>
  <div id="cesiumContainer" ref="cesiumContainer"></div> 
</template>
<style scoped>
 #cesiumContainer{
    position: absolute;
    width: 100%;
    height: 100%;
 }
 .board{
  position: absolute;
  top:380px;
  left: 525px;
  z-index: 9999;
 }
 .score{
   position: absolute;
   top:90px;
   left: 180px;
   z-index: 999;
 }
 .tem{
   position: absolute;
   top: 70px;
   right: 80px;
   z-index: 999;
 }  
 .bar{
   position: absolute;
   top: 280px;
   right: 20px;
   z-index: 999;
 }
 .gauge{
   position: absolute;
   top: -140px;
   left: 340px;
   z-index: 999;
 }
</style>
 
<!-- <script setup lang="ts">
//引入组合式API函数之生命周期函数
import { onMounted } from 'vue';
//获取仓库
import useUserStore from '@/store/modules/user';
const userStore = useUserStore();
//目前首页挂载完毕发请求获取用户信息
onMounted(() => {
    userStore.userInfo();
})
</script> -->
