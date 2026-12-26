<script setup>
import { onMounted, onUnmounted, ref } from "vue";
import * as Cesium from "cesium";
import { ElMessage } from "element-plus";
// 无人机位置空间信息
import latlng from '@/components/cesiumComponents/BigLatLon.vue'
// cesium 罗盘插件导入
import CesiumNavigation from 'cesium-navigation-es6'
import axios from "axios";
import { h } from 'vue'
import { ElNotification } from 'element-plus'
import forbiddenArea from '@/assets/json/ncBand.json'
import bufferArea from '@/assets/json/ncBuffer.json'
import clearArea from '@/assets/json/ncLimitHeight.json'
// import AllAare from '@/assets/json/flight_map.json' // 假全国航区数据，被骗了，后期换真数据取消注释即可渲染
// 获取禁飞区等数据
const forbiddenCoords = forbiddenArea.features[0].geometry.coordinates[0]
const bufferCoords = bufferArea.features[0].geometry.coordinates[0]
const clearCoords = clearArea.features[0].geometry.coordinates[0]

// const Allcoods = []
// AllAare.features.forEach(area => {
//   Allcoods.push(area.geometry.coordinates[0])
// });
// 坐标修改函数封装
const arrayForCesium = (Coords,Zones) => {
  for (let i =0; i < Coords.length; i++){
    const newCoord =  Cesium.Cartesian3.fromDegrees(Coords[i][0], Coords[i][1])
    Zones.push(newCoord);
  }
  return Zones
};
const explianInfo = () => {
  ElNotification({
    title: '说明',
    message: h('i', { style: 'color: teal' }, '红色区域为禁飞区，黄色区域为限高120m区域，橙色区域为机场缓冲区域'),
    position: 'bottom-right',
  })
}
explianInfo()
// viewer挂载到全局
const viewer = ref(null);
 
// 设置cesium的token
Cesium.Ion.defaultAccessToken =  (import.meta.env.VITE_CESIUM_TOKEN || '');

 
  onMounted(() => {

  viewer.value = new Cesium.Viewer("cesiumContainer", {
    imageryProvider: new Cesium.ArcGisMapServerImageryProvider({
      url:
        'https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer'
    }),
    geocoder: true,
    homeButton: false,
    sceneModePicker: true,
    baseLayerPicker: true,
    navigationHelpButton: false,
    shouldAnimate: true,// 是否动画
    animation: false,
    timeline: false,
    fullscreenButton: false,
    vrButton: false,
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
  options.enableCompass= true;
  options.enableZoomControls= true;
  options.enableDistanceLegend= true;
  options.enableCompassOuterRing= true;

  new CesiumNavigation(viewer.value, options);
  const noFlyZones = [];
  arrayForCesium(forbiddenCoords,noFlyZones)

  const heightLimit100mZones = [];
  arrayForCesium(bufferCoords,heightLimit100mZones)

  const heightLimit120mZones = [];
  arrayForCesium(clearCoords,heightLimit120mZones)

  // 多个航区渲染
//   const allZones = [];
//   Allcoods.forEach(area => {
//     const apartPolygonHierarchy = new Cesium.PolygonHierarchy(arrayForCesium(area,allZones));
//     viewer.value.entities.add({
//       name: 'No Fly Zone',
//       polygon: {
//         hierarchy: apartPolygonHierarchy,
//         material: Cesium.Color.RED.withAlpha(0.5),
//         height: 0
//       }
//   });
// });

   // 渲染禁飞区
    const polygonHierarchy = new Cesium.PolygonHierarchy(noFlyZones);
    viewer.value.entities.add({
      name: 'No Fly Zone',
      polygon: {
        hierarchy: polygonHierarchy,
        material: Cesium.Color.RED.withAlpha(0.5),
        height: 0
      }
  });

  // 10km缓冲区
    const eightLimit100PolygonHierarchy = new Cesium.PolygonHierarchy(heightLimit100mZones);
    viewer.value.entities.add({
      name: 'flight buffer',
      polygon: {
        hierarchy: eightLimit100PolygonHierarchy,
        material: Cesium.Color.ORANGE.withAlpha(0.5),
        height: 0
      }
    });

  // 渲染限高120m区域 - 净空区
    const heightLimit120PolygonHierarchy = new Cesium.PolygonHierarchy(heightLimit120mZones);
    viewer.value.entities.add({
      name: 'Height Limit 120m',
      polygon: {
        hierarchy: heightLimit120PolygonHierarchy,
        material: Cesium.Color.YELLOW.withAlpha(0.5),
        height: 0
      }
    });
});
onUnmounted(() => {
  viewer.value.destroy();
});
</script>
<template>
  <!-- 无人机位置信息显示组件 -->
  <latlng />
  <!-- 航区管理面板添加 -->
  <Area />
  <div id="cesiumContainer" ref="cesiumContainer"></div> 
</template>
<style scoped>
 #cesiumContainer{
    position: relative;
    width: 100%;
    height: 100%;
 }
</style>
 
