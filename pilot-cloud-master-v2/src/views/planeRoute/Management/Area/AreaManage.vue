<template>
  <div class="uavRoutePlanBox" :class="{ hide: !isShow, show: isShow }">
    <div id="cesiumContainer" ref="cesiumContainerRef"></div>
    <div id="toolTip"/>
    <!-- <div class="body"> -->
    <div class="body" :class="{ 'open': isOpen }">
        <img v-if="areaStore.is_edit" @click="openSideDrawer" src="@/assets/icons/left-arrow.svg" alt="侧拉栏图标" class="toggle-icon" :class="{ 'rotated': isOpen }"
        style="position: relative;z-index: 1005;cursor: pointer;border: none;left:303px;top:300px" />
     <BorderBox13 v-if="showSonComponent && areaStore.is_edit === true" style="position: absolute;height: 740px;left: 10px;top:10px;z-index: 6;width: 310px;border-radius: 8px;text-align: left;background-color: color-mix(in srgb, var(--command-panel) 80%, transparent);opacity: 0.98;padding: 15px;color: #fff;">
      <div class="routerOptions">
      <div class="form-item">
        <span class="form-label"> 航飞区域 </span>
        <div class="form-connect">
          <el-button type="primary" style="width: 250%" @click="drawPoly()">
            绘制
          </el-button>
        </div>
      </div>
      <div class="form-item">
        <div class="form-connect">
          <el-button type="primary" @click="beginCalc()"> 开始计算 </el-button>

          <el-button type="success" @click="moniFly()"> 模拟飞行 </el-button>
          <el-button type="danger" @click="cleanEntity()">清除</el-button>
        </div>
        <div class="file">
          <el-button type="primary" @click="download3DKMZ(areaStore.area)">下载航线文件</el-button>
          <!-- <downloadRoute /> -->
          <minio />
        </div>
        <div class="shp">
          <shpTable />
        </div>
        <div style="display: flex;align-items: center;justify-content: center;width: 91.4%;position:absolute;top: 23%;">
          <shpKmzMakers />
          <el-button type="primary" style="margin-left: -2.5%;" @click="getModifyRouter(areaStore.pointList,settingHeight)">生成模拟json</el-button>
        </div>
        <waypointFlight />
      </div>
    </div>
    <el-button type="primary" style="position:absolute;top:95%;margin-bottom: 5px;margin-left: 4.3%;width: 86.9%;z-index: 9;" @click="areaStore.toggleEdit()">完成编辑</el-button>
    </BorderBox13>
    </div>
  </div>
  <!-- 无人机视频流组件 -->
  <!-- <Stream /> -->
  <!-- 无人机位置信息组件 -->
  <!-- <latlng /> -->
</template>
<script setup>
import { onMounted, ref, watch } from "vue";
import * as Cesium from "cesium";
// 导入turf，用于计算交点
import * as turf from '@turf/turf'
import MQTT from 'mqtt';
import { ElMessage } from 'element-plus';
import minio from '../../../../components/minIO/minIO.vue'
// import Stream from '../LiveStream/liveStream.vue'// 直播组件
import latlng from '../../../../components/cesiumComponents/ShowLatLon.vue'// 无人机位置信息显示组件
import downloadRoute from '../../../../components/pilotRoute/LmakeSavePilotRoute.vue'// 下载航线组件
// cesium 罗盘插件导入
import CesiumNavigation from 'cesium-navigation-es6'
import shpTable from '../../../../components/shp/showShpTable.vue'// shp文件组件 
import { BorderBox13 } from "@kjgl77/datav-vue3";
import useCzmAreaStore from "@/store/editOrOnduty/czmArea"
import shpKmzMakers from '@/components/shp/downloadKMZFile.vue'
import { DRONE_TYPE } from '@/types/device';
import handleClick from '@/utils/Generator/getKMZ'
import { expandPoints } from '@/utils/routeModel/photographic '// 用于摄影测量
import { ipConfig } from "@/types/ip_sn";
import { getModifyRouter } from '@/utils/routeModel/ModifyModel'
import waypointFlight from "./droneRoute/waypointFlight.vue";
const areaStore = useCzmAreaStore()  
const _2DCoords = ref([]) // 2D坐标
const _3DCoords = ref([]) // 3D坐标
const settingHeight = ref(100) // 设定的航高
var droneRouteMode = ref('') // 无人机航线模式
const download3DKMZ = (_3DCoordList) =>{
  if (polyArr.length === 0) {
    ElMessage.error("未检测到航飞区域");
    return -1;
  }
  _2DCoords.value = _3DCoordList.map(item => {return [item[0], item[1]]})
  let new2DCoords = _2DCoords.value.map(item => {return [item[0], item[1]]})
  console.log('new2DCoords',new2DCoords)
  handleClick(new2DCoords)
}
// 航线


// cesium
var polyArr = [] // 面数据集合
var jdArrs = [] // 交点数据集合
var linesArrs = [] // 线数据集合

// 定义响应式数据
const isShow = ref(true);// 是否显示
const hfDistance = ref(100);// 飞行高度
const isFly = ref(false);// 是否飞行
var isCalculate = ref(false);// 是否计算
  const isOpen = ref(true)
  const openSideDrawer = () => {
    isOpen.value = !isOpen.value;
  }

const mqttTopic = 'drone/topic'; // 无人机订阅的主题
//mqtt配置
let options = {
  username: (import.meta.env.LOCAL_MQTT_USERNAME || ''),
  password: (import.meta.env.LOCAL_MQTT_PASSWORD || ''),//密码
  clientId: 'mqttjs_' + Math.random().toString(16).substr(2, 8),// 随机生成客户端ID
  connectTimeout: 600000,
  keepalive: 10,//心跳，单位秒，如果后台开启监听可以快速知道有没有退出
  clean: true,
  reconnecrPeriod: 3000,//重连周期,1000毫秒，两次之间的时间间隔
  resubscribe: true,//如果连接断开并重新连接，则会再次自动订阅已订阅的主题（默认true）
}
//ws wss是在h5网页上websoket协议 而wx wxs是针对微信小程序使用 当然如果你用uniapp做app的话 使用的也是wx 
const client = MQTT.connect(`ws://${ipConfig.ip}:8083/mqtt`, options);
client.on('connect', (res) => {
  // ElMessage.success("MQTT链接成功")
  client.subscribe(mqttTopic, (err) => {
    if (!err) {
      // ElMessage.success("MQTT订阅成功")
    }
  })
}).on('message', (topic, message) => {
  console.log(topic, JSON.parse(message))
  //接受服务端信息
}).on('error', () => {
  console.log('error')
  //重新连接
  client.reconnect()
})
// MQTT消息接收回调
client.on('message', (topic, message) => {
  console.log(`从主题${topic}接收到消息: ${message.toString()}`);
});
// 监视是否显示
watch(isShow, (newValue, oldValue) => {
  console.log(`isShow changed from ${oldValue} to ${newValue}`);
});
// 设置cesium的token
Cesium.Ion.defaultAccessToken =
  (import.meta.env.VITE_CESIUM_TOKEN_2 || '');

// 根据cesium组件变换选择是否显示基于cesium的操作组件
const cesiumContainerRef = ref(null)
const showSonComponent = ref(true)

onMounted(() => {
  // 组件隐藏
  if(cesiumContainerRef.value){
    if(cesiumContainerRef.value.offsetWidth<300){
      showSonComponent.value = false
    }
    else{
      showSonComponent.value = true
    }
  }

  // cesium
  var viewer = new Cesium.Viewer("cesiumContainer", {
    // imageryProvider: new Cesium.ArcGisMapServerImageryProvider({
    //   url:
    //     'https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer'
    // }),
    terrainProvider: new Cesium.createWorldTerrain({
      requestWaterMask: true,
      requestVertexNormals: true,
      willReadFrequently: true,
    }),
    geocoder: true,
    homeButton: false,
    sceneModePicker: true,
    baseLayerPicker: true,
    navigationHelpButton: false,
    shouldAnimate: false,
    animation: false,
    timeline: false,
    fullscreenButton: false,
    vrButton: false,
    // 关闭点选出现的提示框
    selectionIndicator: false,
    infoBox: false,
  });
  viewer._cesiumWidget._creditContainer.style.display = "none";
  viewer.scene.globe.depthTestAgainstTerrain = true; // 开启地形深度检测
  viewer.camera.flyTo({
    destination: Cesium.Cartesian3.fromDegrees(115.818215, 28.717878, 3000),
    orientation: {
      heading: Cesium.Math.toRadians(0.0),// 左右方向
      pitch: Cesium.Math.toRadians(-90.0),// 上下方向
      roll: Cesium.Math.toRadians(0.0),// // 镜头（屏幕）到定位目标点（实体）的距离
    },
    duration: 0 // 飞行时间
  })
  window.viewer = viewer;
  var options = {}
  // 用于启用或禁用罗盘。true是启用罗盘，false是禁用罗盘。默认值为true。如果将选项设置为false，则罗盘将不会添加到地图中。
  options.enableCompass= true;
  // 用于启用或禁用缩放控件。true是启用，false是禁用。默认值为true。如果将选项设置为false，则缩放控件 将不会添加到地图中。
  options.enableZoomControls= true;
  // 用于启用或禁用距离图例。true是启用，false是禁用。默认值为true。如果将选项设置为false，距离图例将不会添加到地图中。
  options.enableDistanceLegend= true;
  // 用于启用或禁用指南针外环。true是启用，false是禁用。默认值为true。如果将选项设置为false，则该环将可见但无效。
  options.enableCompassOuterRing= true;
  new CesiumNavigation(viewer, options);
},
);
// onUnmounted(() => {
//   // 清理资源-- viewer
//   viewer.destroy();
// });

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
// 清理entity
function cleanEntity() {
  var viewer = window.viewer;
  removeEntityLikeName(viewer, "uav-");
  cleanEntityCollection(viewer, "uav");
  removeEntityLikeName(viewer, "uav-tmp-fly");
  polyArr = [];
  viewer.clockViewModel.shouldAnimate = false;
  viewer.trackedEntity = undefined;
  isFly.value = false;
}
// 清除实体
function endClose() {
  // viewer.entities.removeAll();
  cleanEntity()
}
// 画航飞区域
function drawPoly() {
  var viewer = window.viewer;
  endClose()
  // 创建屏幕空间事件处理器，用于处理鼠标事件
  var handler = new Cesium.ScreenSpaceEventHandler(viewer.scene.canvas);
  _3DCoords.value =[]
  polyArr = []; // 用于存储多边形的顶点数组
  var positions = []; // 点集合，用于存储绘制多边形的每个顶点的笛卡尔坐标
  var tempPoints = []; // 临时点集合，用于存储经纬度信息
  var polygon = null; // 多边形实体，初始为 null
  var tooltip = document.getElementById("toolTip"); // 获取页面上的 tooltip 元素
  var cartesian = null; // 用于存储当前鼠标位置的笛卡尔坐标
  // 鼠标移动事件
  handler.setInputAction(function (movement) {
    tooltip.style.left = movement.endPosition.x + 3 + "px"
    tooltip.style.top = movement.endPosition.y - 25 + "px"

    tooltip.innerHTML = "<p>单击开始，鼠标右击结束</p>";
    const ray = viewer.camera.getPickRay(movement.endPosition);
    cartesian = viewer.scene.globe.pick(ray, viewer.scene);

    if (positions.length >= 2) {
      if (!Cesium.defined(polygon)) {
        polygon = new PolygonPrimitive(positions);
      } else {
        positions.pop();
        positions.push(cartesian);
      }
    }
  }, Cesium.ScreenSpaceEventType.MOUSE_MOVE);
  // 左击鼠标事件
  handler.setInputAction(function (movement) {
    tooltip.style.display = "block";
    tooltip.style.left = movement.position.x + 3 + "px";
    tooltip.style.top = movement.position.y - 25 + "px";
    tooltip.innerHTML = "<p>单击开始，鼠标右击结束</p>";
    // ray通过鼠标点击的位置获取射线
    // const ray = viewer.camera.getPickRay(ellipsoid.cartesianToCartographic(adjustRayPostion));
    const ray = viewer.camera.getPickRay(movement.position);
    // cartesian是三维坐标
    cartesian = viewer.scene.globe.pick(ray, viewer.scene);
    if (positions.length === 0) {
      positions.push(cartesian.clone());
    }
    positions.push(cartesian);
    // 在三维场景中添加点
    var cartographic = Cesium.Cartographic.fromCartesian(
      positions[positions.length - 1]
    );
    var longitudeString = Cesium.Math.toDegrees(cartographic.longitude);
    var latitudeString = Cesium.Math.toDegrees(cartographic.latitude);
    var heightString = cartographic.height;
    tempPoints.push({
      lon: longitudeString,
      lat: latitudeString,
      hei: heightString,
    });
    console.log("tempPoints", tempPoints);
    areaStore.rectangleCoordinate = tempPoints
    // wgs84 三维坐标存储，经纬度和绝对航高
    _3DCoords.value.push([longitudeString,latitudeString,heightString])
  }, Cesium.ScreenSpaceEventType.LEFT_CLICK);
  // 右击鼠标事件
  handler.setInputAction(function () {
    handler.destroy();
    tooltip.style.display = "none";
    positions.pop();
    polyArr = positions;
    console.log(expandPoints(tempPoints,0.2))
    areaStore.photographicCoordinate = expandPoints(tempPoints,0.2)
  }, Cesium.ScreenSpaceEventType.RIGHT_CLICK);
  areaStore.saveAreaToLocal(_3DCoords.value)
  var PolygonPrimitive = (function () {
    function _(positions) {
      this.options = {
        // options = {
        name: "uav-poly",
        polygon: {
          hierarchy: [],
          // perPositionHeight : true,
          material:
            Cesium.Color.fromCssColorString("#fafafa").withAlpha(0.5),
        },
      };

      this.hierarchy = { positions };
      this._init();
    }

    _.prototype._init = function () {
      var _self = this;
      var _update = function () {
        return _self.hierarchy;
      };
      // 实时更新polygon.hierarchy
      this.options.polygon.hierarchy = new Cesium.CallbackProperty(
        _update,
        false
      );
      viewer.entities.add(this.options);
    };
    return _;
  })();
}
// 开始计算
function beginCalc() {
  isCalculate.value = true;
  console.log("polyArr", polyArr)
  if (polyArr.length === 0) {
    ElMessage.error("未检测到航飞区域");
    return -1;
  }
  var viewer = window.viewer;
  // 清除之前计算结果entity
  removeEntityLikeName(viewer, "uav-tmp");
  // Computes a bounding rectangle enclosing the list of 2D points. The rectangle is oriented with the corner at the bottom left.
  var geodesic = Cesium.BoundingRectangle.fromPoints(polyArr);
  // Creates the smallest possible Rectangle that encloses all positions in the provided array.
  var rectangle = Cesium.Rectangle.fromCartesianArray(polyArr);
  // 把面拆分成线并转换为经纬度格式存储
  var polyLines = [];
  polyArr.map((res, index) => {
    var tmp = [];
    var ellipsoid = viewer.scene.globe.ellipsoid;
    var cartesian3 = new Cesium.Cartesian3(res.x, res.y, res.z);
    var cartographic = ellipsoid.cartesianToCartographic(cartesian3);
    var cartesian31 = null;
    var cartographic1 = null;
    if (index === polyArr.length - 1) {
      // 最后一个点连接起点
      cartesian31 = new Cesium.Cartesian3(
        polyArr[0].x,
        polyArr[0].y,
        polyArr[0].z
      );
      cartographic1 = ellipsoid.cartesianToCartographic(cartesian31);

      tmp.push([
        [
          Cesium.Math.toDegrees(cartographic.longitude),
          Cesium.Math.toDegrees(cartographic.latitude),
        ],
        [
          Cesium.Math.toDegrees(cartographic1.longitude),
          Cesium.Math.toDegrees(cartographic1.latitude),
        ],
      ]);
      // 其他点连接下一个点
    } else {
      cartesian31 = new Cesium.Cartesian3(
        polyArr[index + 1].x,
        polyArr[index + 1].y,
        polyArr[index + 1].z
      );
      cartographic1 = ellipsoid.cartesianToCartographic(cartesian31);

      tmp.push([
        [
          Cesium.Math.toDegrees(cartographic.longitude),
          Cesium.Math.toDegrees(cartographic.latitude),
        ],
        [
          Cesium.Math.toDegrees(cartographic1.longitude),
          Cesium.Math.toDegrees(cartographic1.latitude),
        ],
      ]);
    }
    polyLines.push(tmp);
  });
  // 等高分割矩形
  var bool = geodesic.width < geodesic.height;
  console.log('width', geodesic.width)
  console.log('height', geodesic.height)
  // geodesic.width = 东西方向的宽度
  var len = Math.floor(geodesic.height / (hfDistance.value / 2)); // 高度分割数量
  var step = rectangle.height / len; // 步长
  if (bool) {
    len = Math.floor(geodesic.width / (hfDistance.value / 2)); // 宽度分割数量
    step = rectangle.width / len; // 步长
  }
  jdArrs = []; // 交点集合

  console.log(rectangle, len, step)
  for (var i = 0; i < len; i++) {
    var tmp = null;
    if (bool) {
      tmp = new Cesium.Rectangle(
        rectangle.east - step * (i + 1),
        rectangle.south,
        rectangle.east - step * i,
        rectangle.north
      );
    } else {
      tmp = new Cesium.Rectangle(
        rectangle.west,
        rectangle.north - step * (i + 1),
        rectangle.east,
        rectangle.north - step * i
      );
      // console.log("tmp", tmp)
    }
    // 弧度转换为经纬度
    var tmpLonLat = rectangle2LonLat(tmp);
    // console.log("tmpLonLat", tmpLonLat)
    // 计算交点
    var tmpJdarr = [];
    polyLines.map((res) => {
      var mb = null;
      if (bool) {
        mb = turf.lineString([
          [tmpLonLat[1][0], tmpLonLat[1][1]],
          [tmpLonLat[3][0], tmpLonLat[3][1]],
        ]);
      } else {
        mb = turf.lineString([
          [tmpLonLat[1][0], tmpLonLat[1][1]],
          [tmpLonLat[0][0], tmpLonLat[0][1]],
        ]);
      }

      var intersects = turf.lineIntersect(turf.lineString(res[0]), mb);
      if (intersects.features.length > 0) {
        var tmplatlon = intersects.features[0].geometry.coordinates;
        tmpJdarr.push(tmplatlon);
      }
    });
    // 就近往返
    if (i > 0) {
      var distance1 = turf.distance(
        turf.point(tmpJdarr[0]),
        turf.point(jdArrs[jdArrs.length - 1]),
        { units: "kilometers" }
      );
      var distance2 = turf.distance(
        turf.point(tmpJdarr[1]),
        turf.point(jdArrs[jdArrs.length - 1]),
        { units: "kilometers" }
      );
      //   console.log(i, distance1, distance2)
      if (distance1 > distance2) {
        tmpJdarr = tmpJdarr.reverse();
      }
    }
    // 存储交点
    tmpJdarr.map((res) => {
      jdArrs.push(res);
    });
    console.log("jdArrs", jdArrs)
    areaStore.pointList = jdArrs
  }
  if (Array.isArray(jdArrs) && jdArrs.length > 1) {
    if (jdArrs[0][0] === jdArrs[1][0] && jdArrs[0][1] === jdArrs[1][1]) {
      jdArrs.shift();
    }
  } else {
    // 处理 jdArrs 不是数组或长度小于2的情况
    ElMessage.error("jdArrs is not a valid array or does not have enough elements.");
  }
  // 线数据
  linesArrs = [];
  // 标字
  jdArrs.map((res, index) => {
    viewer.entities.add({
      name: "uav-tmp-point",
      position: Cesium.Cartesian3.fromDegrees(res[0], res[1]),
      label: {
        text: index + "",
        font: "14pt SongTi",
        eyeOffset: new Cesium.Cartesian3(0, 0, -100),
      },
    });
    // 存储线数据
    linesArrs.push(res[0]);
    linesArrs.push(res[1]);
  });
  // console.log("linesArrs", linesArrs)
  // 画方向线
  viewer.entities.add({
    name: "uav-tmp-line",
    // corridor polyline
    polyline: {
      positions: Cesium.Cartesian3.fromDegreesArray(linesArrs),
      material: new Cesium.PolylineArrowMaterialProperty(Cesium.Color.AQUAMARINE),
      // material: new Cesium.PolylineArrowMaterialProperty(Cesium.Color.RED),
      followSurface: true,
      width: 10,
      show: true,
      // 设置贴地
      clampToGround: true
    }
  });
}
// 弧度转换为经纬度
function rectangle2LonLat(coor) {
  const northwest = Cesium.Rectangle.northwest(coor);
  const southwest = Cesium.Rectangle.southwest(coor);
  const northeast = Cesium.Rectangle.northeast(coor);
  const southeast = Cesium.Rectangle.southeast(coor);

  const leftTop = [
    Cesium.Math.toDegrees(northwest.longitude),
    Cesium.Math.toDegrees(northwest.latitude),
  ];
  const leftBottom = [
    Cesium.Math.toDegrees(southwest.longitude),
    Cesium.Math.toDegrees(southwest.latitude),
  ];

  const rightTop = [
    Cesium.Math.toDegrees(northeast.longitude),
    Cesium.Math.toDegrees(northeast.latitude),
  ];

  const rightBottom = [
    Cesium.Math.toDegrees(southeast.longitude),
    Cesium.Math.toDegrees(southeast.latitude),
  ];

  return [leftTop, rightTop, leftBottom, rightBottom];
}
// // 更改航飞间距触发事件
// function distanceHandleChange() {
//   beginCalc();
//   // 重置飞行
//   if (isFly.value) {
//     moniFly();
//   }
// }
// 模拟飞行
function moniFly() {
  var viewer = window.viewer;
  // clockViewModel是否动画，设置为true则动画
  viewer.clockViewModel.shouldAnimate = true;
  isFly.value = true;
  if (!jdArrs || jdArrs.length === 0) {
    ElMessage.error("未检测到航飞区域");
    return -1;
  }
  if(isCalculate.value === false){
    ElMessage.error("请先计算航飞区域");
    return -1;
  }
  isCalculate.value = false;
  // 清除上一个动画
  cleanEntityCollection(viewer, "uav");
  removeEntityLikeName(viewer, "uav-tmp-fly");
  viewer.trackedEntity = undefined;
  // 加载新动画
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
        "data:image/png;base64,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",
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
  var height = 500; // 飞行高度
  var v = 20; // 飞行速度
  var yc = 2; // 重复飞行延迟时间 秒
  // 手动插值
  timesArr.push(0);
  tmp.push(0);
  tmp.push(jdArrs[0][0]);
  tmp.push(jdArrs[0][1]);
  tmp.push(height + Math.random() * 5 + 5);
  for (var i = 0; i < jdArrs.length; i++) {
    var times = 0;
    if (i < jdArrs.length - 1) {
      var from = turf.point(jdArrs[i]);
      var to = turf.point(jdArrs[i + 1]);
      var options = { units: "kilometers" };
      var distance = turf.distance(from, to, options);
      times = Math.round((distance * 1000) / v);
      timeTmp += times;
      timesArr.push(timeTmp);
      tmp.push(timeTmp);
      tmp.push(jdArrs[i + 1][0]);
      tmp.push(jdArrs[i + 1][1]);
      tmp.push(height + Math.random() * 5 + 5);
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
  czml[1].path.trailTime = timesArr[2];
  czml[1].position.cartographicDegrees = tmp;

  // 加载CZML
  var dataSource = viewer.dataSources.add(Cesium.CzmlDataSource.load(czml));
  // 加载同步扫描椎体
  dataSource
    .then(function (dataSource) {
      var entity = dataSource.entities.getById("path");
      entity.viewFrom = new Cesium.Cartesian3(0.0, -1000.0, 1500.0);
      viewer.trackedEntity = entity;
      var cylinderEntitys = addFrustum({
        length: 510.0,
        topRadius: 0.0,
        bottomRadius: hfDistance.value / 2,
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
          var hei = cartographic.height / 1.9;
          property.addSample(
            time,
            Cesium.Cartesian3.fromDegrees(lng, lat, hei)
          );
        }
      }
      cylinderEntitys.position = property;
    })
    .catch(function (error) {
      window.alert(error);
    });
}
// 创建视锥体
function addFrustum(option) {
  var viewer = window.viewer;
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
/**
* 创建或更新一个适应地形的 Polyline 实体
* @param {Cesium.Viewer} viewer - Cesium Viewer 实例
* @param {string} entityId - 实体ID
* @param {Array} positions - 经纬度坐标数组，格式为 [[经度, 纬度], ...]
* @param {number} [defaultHeight=100] - 无地形数据时使用的默认高度（米）
* @returns {Promise<Cesium.Entity>} - 返回创建的 Polyline 实体 Promise
*/
function createOrUpdateTerrainAwarePolyline(viewer, entityId, positions, defaultHeight = 100) {
  const polylineEntityPromise = positions.reduce((promise, [longitude, latitude]) => {
    return promise.then((currentEntity) => {
      // 将经纬度转换为笛卡尔坐标
      const cartesian = Cesium.Cartesian3.fromDegrees(longitude, latitude);
      // 查询地形高度
      return viewer.scene.globe.getHeight(cartesian).then((height) => {
        // 如果没有地形数据，使用默认高度
        const finalHeight = height !== undefined ? height : defaultHeight;
        // 更新点坐标
        const updatedPosition = Cesium.Cartesian3.clone(cartesian, finalHeight);
        // 如果是第一个点，创建新的 Polyline 实体
        if (!currentEntity) {
          return createPolylineEntity(viewer, entityId, [updatedPosition]);
        }
        // 否则更新现有实体的 Polyline 位置
        const polyline = currentEntity.polyline.positions;
        polyline.value.push(updatedPosition);
        return currentEntity;
      });
    });
  }, Promise.resolve(null));

  return polylineEntityPromise;

  /**
   * 创建一个新的 Polyline 实体
   * @param {Cesium.Viewer} viewer - Cesium Viewer 实例
   * @param {string} entityId - 实体ID
   * @param {Array} positions - 初始的笛卡尔坐标数组
   * @returns {Cesium.Entity} - 创建的 Polyline 实体
   */
  function createPolylineEntity(viewer, entityId, positions) {
    const entity = viewer.entities.add({
      id: entityId,
      polyline: {
        positions: new Cesium.CallbackProperty(() => positions, false),
        material: new Cesium.PolylineArrowMaterialProperty(Cesium.Color.AQUAMARINE),
        followSurface: false,
        width: 10,
      },
    });
    return entity;
  }
}

// onUnmounted(() => {
//   viewer.destroy();
// });
</script>
  <style scoped>
  .show {
    display: block;
  }

  .routerOptions {
    position: absolute;
    height: 95%;
    width: 100%;
    overflow-y: auto;
  }

  .uavRoutePlanBox {
    width: 100%;
    height: 100%;
  }

  #toolTip {
    display: none;
    pointer-events: none;
    position: fixed;
    background: rgba(0, 0, 0, 0.5);
    z-index: 10;
    opacity: 0.8;
    border-radius: 4px;
    padding: 4px 8px;
    white-space: nowrap;
    font-family: 黑体;
    color: white;
    font-weight: bolder;
    font-size: 14px;
  }

  /* 可视域 */
  #cesiumContainer {
    width: 100%;
    height: 100%;
  }

  .body {
    position: absolute;
    left: 10px; /* 初始位置在屏幕内 */
    top: 10px;
    z-index: 8;
    width: 300px;
    text-align: left;
    /* background-color: var(--command-panel); */
    opacity: 0.98;
    padding: 15px;
    color: #fff;
    transition: transform 0.5s ease; /* 添加过渡效果，0.5 秒完成动画 */
    background-color: transparent; /* 红色半透明背景，便于查看边界 */
  }

  .body.open {
    transform: translateX(0); /* 保持在屏幕内 */
  }

  .body:not(.open) {
     transform: translateX(calc(-100% - 10px)); /* 向左滑动 310px（包含元素宽度和左侧边距），移出屏幕 */
  }

  .routeInfo {
    position: relative;
    margin-left: 5px;
    margin-top: 15px;
    padding: 5px;
    width: 250px;
    border-radius: 5px;
  }

  .infoItem {
    padding: 8px 0;
    border-radius: 6px;
    box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
    flex: 1;
    min-width: 50px;
  }

  .infoName {
    font-size: 12px;
    color: white;
    text-align: left;
    margin-bottom: 4px;
    font-weight: bold;
  }

  .form-item {
    margin: 5px;
  }

  .form-label {
    display: inline-block;
    width: 100px;
    text-align: center;
    font-size: 16px;
    font-weight: bold;
  }

  .form-connect {
    display: inline-block;
    /* width: calc(100% - 120px); */
  }

  .hide {
    display: none;
  }

  .file {
    margin: 5px;
    display: flex;
    align-items: center;
    justify-content: center;
  }

  .shp {
    margin: 5px;
    display: flex;
    align-items: center;
    justify-content: center;
    margin-top: 0px;
    left: -53px;
  }
  .toggle-icon {
    transition: transform 0.5s ease; /* 添加过渡效果，让旋转更平滑 */
    transform: rotate(180deg); /* 初始状态角度 */
  }

  .toggle-icon.rotated {
    transform: rotate(0deg); /* 旋转 180° */
  }
  </style>