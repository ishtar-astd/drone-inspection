<template>
  <div id="mapContainer" ref="mapContainer" style="min-height: 250px;"></div>
  <div v-if="lineStore.is_edit">
    <el-button style="position: absolute;z-index: 2;top: 20%;margin: 10px;" @click="makeLineFeature" type="primary" :icon="EditPen" circle/>
    <el-button style="position: absolute;z-index: 2;top: 25%;margin: 10px;" @click="makeAreaFeature" type="primary" :icon="Edit" circle/>
    <el-button style="position: absolute;z-index: 2;top: 30%;margin: 10px;" @click="clearMapElements" type="danger" :icon="Delete" circle />
    <!-- 移除原来显示/隐藏建筑巡检区按钮 -->
  </div>
  <!-- 自定义图层切换面板 -->
  <div class="map-type-panel">
    <!-- 标准/卫星 单选切换 -->
    <el-radio-group v-model="mapType" size="small" @change="handleMapTypeChange" class="vertical-radio-group">
      <el-radio :label="'normal'" class="custom-radio">标准图层</el-radio>
      <el-radio :label="'satellite'" class="custom-radio">卫星图层</el-radio>
    </el-radio-group>
    <!-- 路网/路况 复选开关 -->
    <el-checkbox v-model="showRoadNet" size="small" @change="handleRoadNetChange">路网</el-checkbox>
    <el-checkbox v-model="showTraffic" size="small" @change="handleTrafficChange">路况</el-checkbox>
    <!-- 新增：建筑巡检区复选框 -->
    <el-checkbox v-model="showDangerAreasFlag" size="small" @change="toggleDangerAreas">建筑巡检区</el-checkbox>
  </div>
</template>
<script setup>
import { onMounted, ref, watch, onUnmounted } from 'vue';
import AMapLoader from '@amap/amap-jsapi-loader';
import { area, point, points } from '@turf/turf';
import minio from '../../../../components/minIO/minIO.vue'
import downloadRoute from '../../../../components/pilotRoute/LmakeSavePilotRoute.vue'
import shpTable from '../../../../components/shp/showShpTable.vue'
import latlng from '../../../../components/cesiumComponents/ShowLatLon.vue'
import { BorderBox13 } from "@kjgl77/datav-vue3";
import axios from 'axios';
import useLineStore from '@/store/editOrOnduty/line';
import useAreaStore from '@/store/editOrOnduty/area';
import useModeChangeStore from './changeMode';
import { getPointList, insertPoint, getPointById, deletePointById, updatePoint, updatePointCoordinate } from '@/api/postgresql/pointLineAPI'
import { getAreaList, getAreaById } from '@/api/postgresql/areaAPI'
import { createPointDataTemplate } from '@/utils/routeModel/pointLine';
import { gcj02towgs84 } from '@/vendors/coordtransform'
import { useDangerAreaStore } from '@/store/editOrOnduty/dangerArea'
import { buildNonOverlappingPolygon } from '@/utils/aRightArea'
import { getIdForDelete } from '@/utils/Generator/getIdForDelete'
import { ElMessage } from 'element-plus';
// 新增：导入显示/隐藏图标
import { Delete, EditPen, Edit, Open, Remove } from '@element-plus/icons-vue'

// 声明变量
let { pointList, imitPointList, updatePiniaPointList, addPointToLocal, addPointToDB, updatePointToDB, newPointData, removePointByCoordinate, getPointListForDelete,addPointToPenultimate } = useLineStore();
const lineStore = useLineStore()
const areaStore = useAreaStore()
const modeChangeStore = useModeChangeStore()
let polyline = ref(null);
let polygon = ref(null);
let pointCount = ref(0);
let areaCount = ref(0);
let captureCount = ref(0);
let areaSize = ref(0);
let areaId = ref(1)
let map = null;
const markers = ref([]);
let coordinates = ref([]);
let capturedCoordinates = ref([]);
const areaMarkers = ref([]);
let areaCoordinates = ref([]);
let areaById = ref([])

// 建筑巡检区多边形存储
const dangerAreaPolygons = ref([]);

// 地图类型相关变量
const mapType = ref('normal'); // 初始地图类型：标准图层
const showRoadNet = ref(false); // 路网显示状态
const showTraffic = ref(false); // 路况显示状态
const normalLayer = ref(null); // 标准地图图层实例
const satelliteLayer = ref(null); // 卫星地图图层实例
const roadNetLayer = ref(null); // 路网图层实例
const trafficLayer = ref(null); // 路况图层实例
const mouseTool = ref(null); // 鼠标工具实例
// 新增：建筑巡检区显示状态
const showDangerAreasFlag = ref(false);

const amapKey = (import.meta.env.VITE_AMAP_KEY_3 || '');
const securityCode = (import.meta.env.VITE_AMAP_SECURITY_CODE || '');
const mapContainer = ref(null);
const showSonComponent = ref(true)

var polylineEditor;
var polygonEditor

// function makeLineFeature() {
//   pointList = []
//   polylineEditor.setTarget();
//   polylineEditor.open();
// }

const makeLineFeature = ()=>{
  if(mouseTool.value){
    mouseTool.value.close()
    mouseTool.value = null
  }
  mouseTool.value = new AMap.MouseTool(map);
  mouseTool.value.polyline({
    zIndex: 999,
    lineJoin:"round",
    strokeColor: "#3366FF",
    strokeOpacity: 1,
    strokeWeight: 6,
    strokeStyle: "dashed",
    strokeDasharray: [10, 5],
    showDir: true,
  });

  mouseTool.value.on('draw', function (event) {
   polyline.value = event.obj;
   mouseTool.value.close();
   mouseTool.value = null;
    if(polylineEditor){
    polylineEditor.close()
   }
   polylineEditor = new AMap.PolylineEditor(map, polyline.value);
  })
}

function makeAreaFeature() {
  polygonEditor.setTarget();
  polygonEditor.open();
}

function updateCapturedPoints(map, newPointList) {
  if (polyline.value) {
    map.remove(polyline.value);
  }
  polyline.value = null;
  markers.value.forEach(marker => {
    marker.setMap(null);
  });
  markers.value = [];
  captureCount.value = newPointList.length;
  capturedCoordinates.value = newPointList;
  lineStore.lineLength = AMap.GeometryUtil.distanceOfLine(newPointList);
  lineStore.isClockwise = AMap.GeometryUtil.isClockwise(newPointList) ? "顺时针" : "逆时针";
  
  polyline.value = new AMap.Polyline({
    path: newPointList,
    strokeColor: "#44a5fb",
    strokeOpacity: 0.9,
    strokeWeight: 6,
    strokeDasharray: [10, 5],
  });
  map.add(polyline.value);

  newPointList.forEach((point, index) => {
    const marker = new AMap.Marker({
      position: point,
      title: `航点${index + 1}`,
      content: `<div style="font-size: 10px;font-weight:bold">${point.join(', ')}</div>`,
      offset: new AMap.Pixel(-10, -34),
    });
    marker.setMap(map);
    markers.value.push(marker);
  });

  for (let i = 0; i < newPointList.length - 1; i++) {
    let midCoord = [newPointList[i][0] + (newPointList[i + 1][0] - newPointList[i][0]) / 2, newPointList[i][1] + (newPointList[i + 1][1] - newPointList[i][1]) / 2];
    let betweenLength = AMap.GeometryUtil.distance(new AMap.LngLat(newPointList[i][0], newPointList[i][1]), new AMap.LngLat(newPointList[i + 1][0], newPointList[i + 1][1]));
    let singleLineLength = new AMap.Marker({
      position: midCoord,
      content: `<div style="font-size: 9px;color:#ff0000;font-weight:bold">${betweenLength.toFixed(2)}m</div>`,
      offset: new AMap.Pixel(0, 0),
    });
    singleLineLength.setMap(map);
    markers.value.push(singleLineLength);
  }
}

// 定义清理地图元素的函数
function clearMapElements() {
  ElMessage.success("清除地图元素")
  if (polyline.value) {
    map.remove(polyline.value);
    polyline.value = null;
  }
  markers.value.forEach(marker => {
    marker.setMap(null);
  });
  markers.value = [];

  if (polygon.value) {
    polygon.off("mouseover");
    polygon.off("mouseout");
    map.remove(polygon.value);
    polygon.value = null;
  }
  areaMarkers.value.forEach(marker => {
    marker.setMap(null);
  });
  areaMarkers.value = [];
  capturedCoordinates.value = [];

  // 清除建筑巡检区
  dangerAreaPolygons.value.forEach(poly => {
    poly.setMap(null);
  });
  dangerAreaPolygons.value = [];
}

// 从localStorage加载建筑巡检区数据
const loadDangerAreas = () => {
  const store = useDangerAreaStore();
  store.loadFromLocalStorage();
  return store.dangerAreas;
};

// 渲染建筑巡检区多边形
const renderDangerAreas = () => {
  if (!map) {
    ElMessage.error('地图实例未加载，请稍后重试');
    return;
  }
  
  // 清除现有建筑巡检区
  dangerAreaPolygons.value.forEach(poly => {
    poly.setMap(null);
  });
  dangerAreaPolygons.value = [];

  // 创建新的建筑巡检区多边形
  const dangerAreas = loadDangerAreas();
  dangerAreas.forEach(area => {
    const polygon = new AMap.Polygon({
      path: area.path,
      strokeColor: "#DC143C",
      strokeWeight: 6,
      strokeOpacity: 0.6,
      fillColor: '#00B2D5',
      fillOpacity: 0.1,
      zIndex: 900,
      map: map
    });
    dangerAreaPolygons.value.push(polygon);
  });
};

// 新增：切换建筑巡检区显示状态
const toggleDangerAreas = () => {
  if (showDangerAreasFlag.value) {
    renderDangerAreas();
  } else {
    dangerAreaPolygons.value.forEach(poly => {
      poly.setMap(null);
    });
    dangerAreaPolygons.value = [];
  }
};

// 地图类型切换方法
const handleMapTypeChange = (val) => {
  if (map) {
    if (val === 'normal') {
      // normalLayer.value.show();
      satelliteLayer.value.hide();
    } else if (val === 'satellite') {
      // normalLayer.value.hide();
      satelliteLayer.value.show();
    }
  }
};

// 路网切换方法
const handleRoadNetChange = (val) => {
  if (map) {
    if (val) {
      if (!roadNetLayer.value) {
        roadNetLayer.value = new AMap.TileLayer.RoadNet();
        map.add(roadNetLayer.value);
      } else {
        roadNetLayer.value.show();
      }
    } else {
      if (roadNetLayer.value) {
        roadNetLayer.value.hide();
      }
    }
  }
};

// 路况切换方法
const handleTrafficChange = (val) => {
  if (map) {
    if (val) {
      if (!trafficLayer.value) {
        trafficLayer.value = new AMap.TileLayer.Traffic();
        map.add(trafficLayer.value);
      } else {
        trafficLayer.value.show();
      }
    } else {
      if (trafficLayer.value) {
        trafficLayer.value.hide();
      }
    }
  }
};

onMounted(async () => {
  if (mapContainer.value) {
    showSonComponent.value = mapContainer.value.offsetWidth >= 300;
  }
    window._AMapSecurityConfig = {
    securityJsCode: securityCode,
  };
  try {
    // 加载高德地图API
    const AMap = await AMapLoader.load({
      key: amapKey,
      version: '2.0',
      // 添加必要插件
      plugins: [
        'AMap.Polyline',
        'AMap.Geolocation',
        'AMap.ToolBar',
        'AMap.HawkEye',
        'AMap.Scale',
        'AMap.ControlBar',
        'AMap.setMapStyle',
        "AMap.PolyEditor",
        "AMap.GeometryUtil",
        'AMap.Polygon',
        'AMap.TileLayer.RoadNet',
        'AMap.TileLayer.Traffic',
        'AMap.TileLayer.Satellite',
        'AMap.MouseTool'
      ],
    });
    
    // 初始化地图
    map = new AMap.Map(mapContainer.value, {
        pitch: 0,
        terrain: true,
        viewMode: '3D',
        rotateEnable: true,
        pitchEnable: true,
        rotation: 0,
        zoom: 16,
        center: [115.826215, 28.715878],
        mapStyle: 'amap://styles/fresh', // 地图样式 
        layers: [] // 初始化时不设置默认图层
    });
    
    // 添加地图控件，移除 AMap.MapType
    map.addControl(new AMap.HawkEye());
    map.addControl(new AMap.Scale());
    map.addControl(new AMap.Geolocation());
    map.addControl(new AMap.ControlBar());
    // map.setMapStyle('amap://styles/fresh');

    // 创建标准地图和卫星地图图层
    normalLayer.value = new AMap.TileLayer({
      zIndex: 0
    });
    satelliteLayer.value = new AMap.TileLayer.Satellite({
      zIndex: 1
    });

    // 添加图层到地图
    map.add([satelliteLayer.value]);

    // 默认显示标准地图
    // normalLayer.value.show();
    satelliteLayer.value.hide();

    // 初始化数据库航点信息
    pointList = await imitPointList()
    await areaStore.imitArea()
    let temp = await getAreaById(areaId.value)
    areaById.value = temp.features.map(function (feature) {
      return feature.geometry.coordinates
    })
    pointCount.value = pointList.length;
    areaCount.value = areaStore.area.length;
    lineStore.lineLength = AMap.GeometryUtil.distanceOfLine(pointList);
    lineStore.deleteId = lineStore.pointList.length-1
    lineStore.isClockwise = AMap.GeometryUtil.isClockwise(pointList) ? "顺时针" : "逆时针";
    areaStore.areaSize = AMap.GeometryUtil.ringArea(areaById.value.map(feature => feature[0]).flat())
    areaStore.typePolygon = AMap.GeometryUtil.typePolygon(areaById.value.map(feature => feature[0]).flat())
    
    watch(() => coordinates.value, (newPointList) => {
      updateMapWithNewPoints(map, newPointList);
    }, { deep: true })
    
    watch(() => areaCoordinates.value, (newAreaPoints) => {
      console.log(newAreaPoints)
      updateArea(map, newAreaPoints);
    }, { deep: true })

    editLine()
  } catch (error) {
    console.error('地图初始化失败:', error);
  }
});

// 更新地图与新航点
function updateMapWithNewPoints(map, newPointList) {
    console.log('updateMapWithNewPoints 函数被调用，新航点列表:', newPointList);
  // 清除旧的polyline和markers
  if (polyline.value) {
    map.remove(polyline.value);
  }
  polyline.value = null;
  markers.value.forEach(marker => {
    marker.setMap(null);
  });
  markers.value = [];
  lineStore.lineLength = AMap.GeometryUtil.distanceOfLine(newPointList);
  lineStore.isClockwise = AMap.GeometryUtil.isClockwise(newPointList) ? "顺时针" : "逆时针";
  // 创建新的polyline
  polyline=new AMap.Polyline({
      path:newPointList,     //设置折线的节点数组
      strokeColor:"#44a5fb",
      strokeOpacity:0.4,
      strokeWeight:3,
      strokeStyle:"dashed",
      strokeDasharray:[10,5],
      showDir:true
  });

  // 创建新的markers
  newPointList.forEach((point, index) => {
    const marker = new AMap.Marker({
      position: point,
      title: `航点${index + 1}`,
      content: `<div style="font-size: 10px;font-weight:bold">${point.join(', ')}</div>`,
      offset: new AMap.Pixel(-10, -34),
    });
    marker.setMap(map);
    markers.value.push(marker);
  });
    // 航点间航线长度
    for(let i=0;i<newPointList.length - 1;i++){
    let midCoord = [newPointList[i][0] + (newPointList[i+1][0] - newPointList[i][0])/2,newPointList[i][1] + (newPointList[i+1][1] - newPointList[i][1])/2]
    let betweenLength = AMap.GeometryUtil.distance(new AMap.LngLat(newPointList[i][0],newPointList[i][1]),new AMap.LngLat(newPointList[i+1][0],newPointList[i+1][1]))
    let singleLineLength = new AMap.Marker({
      position: midCoord,
      content: `<div style="font-size: 9px;color:#ff0000;font-weight:bold">${betweenLength.toFixed(2)}m</div>`,
      offset: new AMap.Pixel(0, 0),
    });
    singleLineLength.setMap(map);
    markers.value.push(singleLineLength);
  }
}

//编辑折线   
const editLine = async() => { 
    //定义折线对象
    polyline=new AMap.Polyline({
        path:pointList,     //设置折线的节点数组
        strokeColor:"#44a5fb",
        strokeOpacity:0.4,
        strokeWeight:3,
        strokeStyle:"dashed",
        strokeDasharray:[10,5]
  });
  
  polyline.setMap(map);
  pointList.forEach((point, index) => {
    const marker = new AMap.Marker({
      position: point,
      title: `航点${index + 1}`,
      content: `<div style="font-size: 10px;font-weight:bold">${point.join(', ')}</div>`,
      offset: new AMap.Pixel(-10, -34),
    });
    marker.setMap(map);
    markers.value.push(marker);
  });

    // 航点间航线长度
    for(let i=0;i<pointList.length - 1;i++){
      let midCoord = [pointList[i][0] + (pointList[i+1][0] - pointList[i][0])/2,pointList[i][1] + (pointList[i+1][1] - pointList[i][1])/2]
      let betweenLength = AMap.GeometryUtil.distance(new AMap.LngLat(pointList[i][0],pointList[i][1]),new AMap.LngLat(pointList[i+1][0],pointList[i+1][1]))
    let singleLineLength = new AMap.Marker({
      position: midCoord,
      content: `<div style="font-size: 9px;color:#ff0000;font-weight:bold">${betweenLength.toFixed(2)}m</div>`,
      offset: new AMap.Pixel(0, 0),
    });
    singleLineLength.setMap(map);
    markers.value.push(singleLineLength);
  }
    //实例化polyEditor
    polylineEditor = new AMap.PolyEditor(map,polyline); 
  polylineEditor.open();

    // 监听addnode事件
    polylineEditor.on('addnode', function(e) {
    addPointToPenultimate([e.lnglat.lng, e.lnglat.lat])//把新点添加到本地浏览器存储，返回当前航点列表长度
    lineStore.longitude = e.lnglat.lng;
    lineStore.latitude = e.lnglat.lat;//存储当前经纬度
    const cache = lineStore.pointList[pointList.length-1] //【6】
    console.log('cache',cache)//缓存当前航点列表最后一个点
    lineStore.deleteId = pointList.length-1 //8
    console.log('新航点列表长度',pointList.length)
    lineStore.removePoint()
    
    addPointToDB(pointList.length-1, `${e.lnglat.lng} ${e.lnglat.lat}`)
    //新点的id为当前更新后的航点数量，以字符串的格式传入新点的经纬度
    //addPointToDB中会根据传入的id，点的坐标字符串，创建一个点模板对象，然后执行插入操作
    addPointToDB(pointList.length,`${cache[0]} ${cache[1]}`)   
  });
    // if(pointCount.value<2){
    //   polylineEditor.off('removenode')
    //   ElMessage.warning("需要至少两点构成航线")
    // }
    // 监听removenode事件
    polylineEditor.on('removenode', async function(e) {
      console.log('删除的节点坐标：',e.lnglat.lng, e.lnglat.lat);
      let deletedId = await getIdForDelete(e.lnglat.lng.toFixed(3), e.lnglat.lat.toFixed(3)) // 获得选中的待删除点的id，使用逐id删除航点接口
    console.log(deletedId)
    lineStore.removePoint()
    pointCount.value--
  });
    // 监听adjust事件       
    polylineEditor.on('adjust', function(e) {
    let ChangedPoints = e.target.getPath();
      coordinates.value = ChangedPoints.map(function(point){
        return [point.lng,point.lat]
    });
    console.log('折线调整后的路径：', coordinates.value);
    updatePiniaPointList(coordinates.value)
    updatePointToDB(coordinates.value)
  });

}

// 编辑多个多边形
const editMultiArea = async () => {
  areaStore.pointList.forEach((area, index) => {
    polygon = new AMap.Polygon({
      path: area,
      fillColor: '#25b1f3',
      strokeOpacity: 1,
      fillOpacity: 0.5,
      strokeColor: '#44a6f9',
      strokeWeight: 4,
      strokeDasharray: [5, 5]
    });

    polygon.on("mouseover", () => {
      polygon.setOptions({
        fillOpacity: 0.7,
        fillColor: '#7bccc4',
      });
    });

    polygon.on("mouseout", () => {
      polygon.setOptions({
        fillOpacity: 0.5,
        fillColor: '#25b1f3',
      });
    });

    polygon.setMap(map);
  });
}

// 编辑单个多边形
const editArea = async () => {
  let temArea = areaById.value.map(feature => feature[0]).flat();
  areaCoordinates.value = temArea;
  areaStore.area = temArea;
  polygon = new AMap.Polygon({
    path: temArea,
    fillColor: '#25b1f3',
    strokeOpacity: 1,
    fillOpacity: 0.5,
    strokeColor: '#003680',
    strokeWeight: 4,
    strokeDasharray: [5, 5]
  });

  polygon.on("mouseover", () => {
    polygon.setOptions({
      fillOpacity: 0.7,
      fillColor: '#7bccc4',
    });
  });

  polygon.on("mouseout", () => {
    polygon.setOptions({
      fillOpacity: 0.5,
      fillColor: '#25b1f3',
    });
  });

  polygon.setMap(map);
  temArea.slice(0, -1).forEach((point, index) => {
    const marker = new AMap.Marker({
      position: point,
      title: `航点${index + 1}`,
      content: `<div style="font-size: 10px;font-weight:bold">${point.join(', ')}</div>`,
      offset: new AMap.Pixel(-10, -34),
    });
    marker.setMap(map);
    areaMarkers.value.push(marker);
  });

  polygonEditor = new AMap.PolyEditor(map, polygon);
  polygonEditor.open();

  polygonEditor.on('addnode', function (e) {
    areaCount.value++
    areaCoordinates.value.push([e.lnglat.lng, e.lnglat.lat])
    console.log(areaCoordinates.value)
  });

  polygonEditor.on('removenode', function (e) {
    console.log('删除的节点坐标：', e.lnglat.lng, e.lnglat.lat);
    areaCount.value--
  });

  polygonEditor.on('adjust', function (e) {
    let ChangedPoints = e.target.getPath();
    console.log('多边形调整后的路径：', ChangedPoints);
    areaCoordinates.value = ChangedPoints.map(function (point) {
      return [point.lng, point.lat]
    });
    areaStore.updatePointList(buildNonOverlappingPolygon(areaCoordinates.value))
  });
}

// 更新多边形数据
const updateArea = async (map, newAreaPoints) => {
  polygon.off("mouseover")
  polygon.off("mouseout")
  map.remove(polygon)

  polygon = null
  areaMarkers.value.forEach(marker => {
    marker.setMap(null);
  });
  areaStore.areaSize = AMap.GeometryUtil.ringArea(newAreaPoints)
  areaStore.typePolygon = AMap.GeometryUtil.typePolygon(newAreaPoints)
  areaMarkers.value = []

  polygon = new AMap.Polygon({
    path: newAreaPoints,
    fillColor: '#25b1f3',
    strokeOpacity: 1,
    fillOpacity: 0.5,
    strokeColor: '#44a6f9',
    strokeWeight: 4,
    strokeDasharray: [5, 5]
  });

  polygon.on("mouseover", () => {
    polygon.setOptions({
      fillOpacity: 0.7,
      fillColor: '#7bccc4',
    });
  });

  polygon.on("mouseout", () => {
    polygon.setOptions({
      fillOpacity: 0.5,
      fillColor: '#25b1f3',
    });
  });

  polygon.setMap(map);

  newAreaPoints.slice(0, -1).forEach((point, index) => {
    const marker = new AMap.Marker({
      position: point,
      title: `航点${index + 1}`,
      content: `<div style="font-size: 10px;font-weight:bold">${point.join(', ')}</div>`,
      offset: new AMap.Pixel(-10, -34),
    });
    marker.setMap(map);
    areaMarkers.value.push(marker);
  });
}

// 组件卸载时清理
onUnmounted(() => {
  if (polyline.value) {
    map.remove(polyline.value);
  }
  if (polygon.value) {
    map.remove(polygon.value);
  }
  markers.value.forEach(marker => {
    marker.setMap(null);
  });
  areaMarkers.value.forEach(marker => {
    marker.setMap(null);
  });
  
  // 清理建筑巡检区
  dangerAreaPolygons.value.forEach(poly => {
    poly.setMap(null);
  });
  dangerAreaPolygons.value = [];
  
  if (map) {
    map.destroy();
  }
});
</script>

<style scoped>
#mapContainer {
  position: relative;
  width: 100%;
  height: 100%;
}
.el-icon-line{
  background: url('../../../../assets/icons/线.png') center center no-repeat;
  background-size: 24px;
}
.el-icon-area {
  background: url('../../../../assets/icons/面.png') center center no-repeat;
  background-size: 24px;
}
/* 自定义图层切换面板样式 */
.map-type-panel {
  position: absolute;
  top: 80px;
  right: 10px;
  background: white;
  border: 1px solid #EBEEF5;
  border-radius: 4px;
  padding: 10px;
  z-index: 1000;
  display: flex;
  flex-direction: column;
  gap: 8px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.1);
}
.vertical-radio-group {
  display: flex;
  flex-direction: column;
  font-weight: bold;
}
.custom-radio {
  font-weight:600 ;
  /* 统一内边距 */
  padding: 4px 0;
  /* 统一字体大小 */
  font-size: 14px;
  /* 统一行高 */
  line-height: 1.5;
  /* 统一外边距 */
  margin: 0;
  /* 统一字体族 */
  font-family: 'Arial', 'Microsoft YaHei', sans-serif;
}
</style>