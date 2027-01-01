<script lang="ts" setup>
import { onMounted, ref, shallowRef, reactive, onBeforeUnmount } from "vue";
import { satellitePicker } from '@/components/cesiumComponents/satellite'
import * as Cesium from "cesium";
import DashboardCards from './component/DashboardCard.vue'
import latlng from '../../components/cesiumComponents/BigLatLon.vue'// 无人机位置信息显示组件
import tsa from './component/tsa.vue'
// cesium 罗盘插件导入
import CesiumNavigation from 'cesium-navigation-es6'
import { EBizCode, ELocalStorageKey, ERouterName } from "@/types";
import { useConnectWebSocket } from '@/hooks/use-connect-websocket'
import EventBus from '@/event-bus/index'
import { useRouter, useRoute } from 'vue-router'
import router from '@/router/index'
import { useMyStore } from '@/store/index'
import { useDJIosdStore } from '@/store/situationAwareness/DJIosd'
import { getTopologies } from '@/api/situation-awareness/topologies'
import { gatewayWsOSD,deviceWsOSD,dockWsOSD} from '@/utils/situationAwareness/DJIosd'
// icon url
import gateway from '@/assets/icons/situationAwareness/pilot.png'
import device from '@/assets/icons/situationAwareness/drone.png'
import dock from '@/assets/icons/situationAwareness/dock.png'

const SCHOOL_BOUNDARY_GEOJSON_URL = '/data/school_boundary1.geojson';
const DJIosdStore = useDJIosdStore()
// viewer挂载到全局
const viewer = shallowRef<Cesium.Viewer | null>(null);
const cesiumContainer = ref<HTMLDivElement>();
const store = useMyStore()
let navigationPlugin: any = null; // 导航插件实例
// 态势感知 gateway、device、dock信息

console.log("gateway",gatewayWsOSD)
console.log("uav",deviceWsOSD)

let tempGateWayOSD = reactive({...gatewayWsOSD})
let temDeviceWsOSD = reactive({...deviceWsOSD})
let temDockWsOSD = reactive({...dockWsOSD})
// 设置cesium的token
Cesium.Ion.defaultAccessToken =
  (import.meta.env.VITE_CESIUM_TOKEN_2 || '');
let $router = useRouter();
let tileset: Cesium.Cesium3DTileset | null = null;
// 用于处理websocket消息
const messageHandler = async (payload: any) => {
  if (!payload) {
    return
  }
  switch (payload.biz_code) {
    case EBizCode.GatewayOsd: {
      store.commit('SET_GATEWAY_INFO', payload.data)
      // console.log('Gateway OSD:', payload.data)
      const { latitude, longitude } = payload.data.host
      tempGateWayOSD.data.host.latitude = latitude
      tempGateWayOSD.data.host.longitude = longitude
      DJIosdStore.gwLat = latitude
      DJIosdStore.gwLon = longitude

      setTimeout(() => {
        createGWPoint(1,DJIosdStore.gwLon,DJIosdStore.gwLat,viewer.value)
      }, 1000)
      break
    }
    case EBizCode.DeviceOsd: {
      store.commit('SET_DEVICE_INFO', payload.data)
      // console.log('Device OSD:', payload.data)
      const { latitude, longitude,attitude_head,attitude_pitch,attitude_roll } = payload.data.host;
      temDeviceWsOSD.data.host.latitude = latitude
      temDeviceWsOSD.data.host.longitude = longitude
      temDeviceWsOSD.data.host.attitude_head = attitude_head
      temDeviceWsOSD.data.host.attitude_pitch = attitude_pitch
      temDeviceWsOSD.data.host.attitude_roll = attitude_roll

      DJIosdStore.droneLon = longitude
      DJIosdStore.droneLat = latitude
      DJIosdStore.dronePitch = attitude_pitch
      DJIosdStore.droneRoll = attitude_roll
      DJIosdStore.droneYaw = attitude_head

      setTimeout(() => {
        createUAVPoint(1,DJIosdStore.droneLon,DJIosdStore.droneLat,viewer.value)
      }, 1000)

      break
    }
    case EBizCode.DockOsd: {
      store.commit('SET_DOCK_INFO', payload.data)
      console.log('Gateway OSD:', payload.data)
      const { latitude, longitude } = payload.data.host
      // setTimeout(() => {
      //   createDockPoint(1,latitude,longitude,viewer.value)
      // }, 500)
      // setTimeout(() => {
      //   createDockPoint(1,DJIosdStore.droneLon,DJIosdStore.droneLat,viewer.value)
      // }, 500)
      break
    }
    case EBizCode.DeviceOnline: {
      store.commit('SET_DEVICE_ONLINE', payload.data)
      break
    }
    case EBizCode.DeviceOffline: {
      store.commit('SET_DEVICE_OFFLINE', payload.data)
      break
    }
    case EBizCode.FlightTaskProgress:
    case EBizCode.FlightTaskMediaProgress:
    case EBizCode.FlightTaskMediaHighestPriority: {
      EventBus.emit('flightTaskWs', payload)
      break
    }
    case EBizCode.DeviceHms: {
      store.commit('SET_DEVICE_HMS_INFO', payload.data)
      break
    }
    case EBizCode.DeviceReboot:
    case EBizCode.DroneOpen:
    case EBizCode.DroneClose:
    case EBizCode.CoverOpen:
    case EBizCode.CoverClose:
    case EBizCode.PutterOpen:
    case EBizCode.PutterClose:
    case EBizCode.ChargeOpen:
    case EBizCode.ChargeClose:
    case EBizCode.DeviceFormat:
    case EBizCode.DroneFormat:
    {
      store.commit('SET_DEVICES_CMD_EXECUTE_INFO', {
        biz_code: payload.biz_code,
        timestamp: payload.timestamp,
        ...payload.data,
      })
      break
    }
    case EBizCode.ControlSourceChange:
    case EBizCode.FlyToPointProgress:
    case EBizCode.TakeoffToPointProgress:
    case EBizCode.JoystickInvalidNotify:
    case EBizCode.DrcStatusNotify:
    {
      EventBus.emit('droneControlWs', payload)
      break
    }
    case EBizCode.FlightAreasSyncProgress: {
      EventBus.emit('flightAreasSyncProgressWs', payload.data)
      break
    }
    case EBizCode.FlightAreasDroneLocation: {
      EventBus.emit('flightAreasDroneLocationWs', payload)
      break
    }
    case EBizCode.FlightAreasUpdate: {
      EventBus.emit('flightAreasUpdateWs', payload.data)
      break
    }
    default:
      break
  }
}
// gw-gateway
// const gwCollection = reactive([])
// const uavCollection = reactive([])
// const dockCollection = reactive([])
// // 初始化 pilot设备集
// if(gatewayWsOSD.data.host.latitude && gatewayWsOSD.data.host.longitude){
//   gwCollection.push(`[${tempGateWayOSD.data.host.latitude},${tempGateWayOSD.data.host.longitude}]`)
// }
// // 初始化 uav设备集
// if(deviceWsOSD.data.host.latitude && deviceWsOSD.data.host.longitude){
//   uavCollection.push(`[${temDeviceWsOSD.data.host.latitude},${temDeviceWsOSD.data.host.longitude}]`)
// }
// 初始化dock设备集
// if(DockWsOSD.data.host.latitude && DockWsOSD.data.host.longitude){
//   dockCollection.push(`[${temDockWsOSD.data.host.latitude},${temDockWsOSD.data.host.longitude}]`)
// }

// 定时存储更新三个osd
const refreshTimer = window.setInterval(() => {
  DJIosdStore.upsertGatewayWsOSD(tempGateWayOSD)
  DJIosdStore.upsertDeviceWsOSD(temDeviceWsOSD)
}, 30000)

// 监听ws 消息
useConnectWebSocket(messageHandler)

onMounted(async () => {
    const token = localStorage.getItem(ELocalStorageKey.Token)
    // 如果没有token，跳转到登录页面
    if (!token) {
      $router.push('/login')
      return
    }
  if (!cesiumContainer.value) return
  viewer.value = new Cesium.Viewer(cesiumContainer.value, {
    ...satellitePicker(),
    geocoder: true,
    homeButton: true,
    sceneModePicker: true,
    baseLayerPicker: true,
    navigationHelpButton: true,
    navigationInstructionsInitiallyVisible: false,
    animation: false,
    timeline: false,
    fullscreenButton: false,
    vrButton: true,
    // 关闭点选出现的提示框
    selectionIndicator: false,
    infoBox: false,
  });
  viewer.value.camera.flyTo({
    destination: Cesium.Cartesian3.fromDegrees(115.821215, 28.718978, 1200),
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
  options.enableCompassOuterRing= true;
  navigationPlugin = new CesiumNavigation(viewer.value, options);
  createGWPoint(1,DJIosdStore.gwLon,DJIosdStore.gwLat,viewer.value)
  // createGWPoint(1,DJIosdStore.gwLon,DJIosdStore.gwLat,viewer.value) // dock
  // createUAVPoint(1,DJIosdStore.droneLon,DJIosdStore.droneLat,viewer.value)
    // 加载 3D Tiles 模型
  viewer.value && load3DTiles(viewer.value);
    try {
    // 加载 GeoJSON 边界
    const response = await fetch(SCHOOL_BOUNDARY_GEOJSON_URL);
    const geojson = await response.json();
    console.log('✅ GeoJSON加载完成');

    // 等待模型加载完成后处理 GeoJSON
    if (tileset) {
      await tileset.readyPromise;
      if (!tileset || !viewer.value) return
      const modelCartographic = Cesium.Cartographic.fromCartesian(tileset.boundingSphere.center);
      const modelAlt = modelCartographic.height;
      
      // 绘制边界
      drawBoundary(viewer.value!, geojson, modelAlt);
      
      // 延迟应用裁剪
      setTimeout(() => {
        tileset && applyClipping(tileset, geojson, modelAlt);
      }, 3000);
    }
  } catch (e) {
    console.error('❌ GeoJSON处理失败：', (e as Error).message);
  }
});
// let radians=Cesium.Math.toRadians（degrees）;//经纬度转弧度
// let degrees=Cesium.Math.toDegrees（radians）;//弧度转经纬度
// //弧度转笛卡尔
// let position = Cesium.Cartesian3.fromRadians(longitude, latitude, height)；//其中，高度默认值为0，可以不用填写；longitude和latitude为弧度
 
// let positions = Cesium.Cartesian3.fromRadiansArray(coordinates);//其中，coordinates格式为不带高度的数组。
 
// let positions = Cesium.Cartesian3.fromRadiansArrayHeights(coordinates);//coordinates格式为带有高度的数组。
 
// //笛卡尔转弧度
// let cartographic= Cesium.Cartographic.fromCartesian(cartesian3)
// 态势感知 - Websocket

// 创建地图要素
const createGWPoint = (i:number, lon:number, lat:number, viewer:any) => {
    if (isNaN(lon) || isNaN(lat)) {
        console.error('Invalid longitude or latitude:', lon, lat);
        return;
    }

    const entityId = `gwPoint-${i}`;
    const entity = viewer.entities.getById(entityId);
    if (entity) {
        viewer.entities.remove(entity); // 移除现有的entity
    }

    // 使用Cartesian3.fromDegrees()方法将经纬度坐标转换为笛卡尔坐标
    const position = Cesium.Cartesian3.fromDegrees(lon, lat, 5);
    viewer.entities.add({
        id: `gwPoint-${i}`, // 设置唯一标识符
        position: position,
        billboard: {
            // 图标图片的URL
            image: gateway,
            // 图标的大小
            width: 32,
            height: 32,
            // 图标的颜色，可以设置为透明等
            color: Cesium.Color.WHITE.withAlpha(0.9),
            // 图标相对于位置的偏移量
            pixelOffset: new Cesium.Cartesian2(0, 0),
            // 图标是否随着相机的旋转而旋转
            alignedAxis: Cesium.Cartesian3.ZERO, // 默认为ZERO，即不旋转
            // 图标相对于地面的高度
            heightReference: Cesium.HeightReference.RELATIVE_TO_GROUND,
        },
        label: {
            text: `lon:${lon.toFixed(6)} lat:${lat.toFixed(6)}`,
            scale: 0.6,
            fillColor: Cesium.Color.WHITE,
            verticalOrigin: Cesium.VerticalOrigin.BOTTOM, // 文本在图标下方
            horizontalOrigin: Cesium.HorizontalOrigin.CENTER, // 文本水平居中
            heightReference: Cesium.HeightReference.RELATIVE_TO_GROUND,
            pixelOffset: new Cesium.Cartesian2(0, -32), // 根据图标大小调整偏移量，使文本显示在图标下方
        },
        show: true
    });
};
const createUAVPoint = (i:number, lon:number, lat:number, viewer:any) => {
    if (isNaN(lon) || isNaN(lat)) {
          console.error('Invalid longitude or latitude:', lon, lat);
          return;
    } 

    const entityId = `uav-${i}`;
    const entity = viewer.entities.getById(entityId);
    if (entity) {
        viewer.entities.remove(entity); // 移除现有的entity
    }

    // 使用Cartesian3.fromDegrees()方法将经纬度坐标转换为笛卡尔坐标
    const position = Cesium.Cartesian3.fromDegrees(lon, lat, 10);
    viewer.entities.add({
        position: position,
        billboard: {
            id: `uav-${i}`, // 设置唯一标识符
            // 图标图片的URL
            image: device,
            // 图标的大小
            width: 32,
            height: 32,
            // 图标的颜色，可以设置为透明等
            color: Cesium.Color.WHITE.withAlpha(0.9),
            // 图标相对于位置的偏移量
            pixelOffset: new Cesium.Cartesian2(0, 0),
            // 图标是否随着相机的旋转而旋转
            alignedAxis: Cesium.Cartesian3.ZERO, // 默认为ZERO，即不旋转
            // 图标相对于地面的高度
            heightReference: Cesium.HeightReference.RELATIVE_TO_GROUND,
        },
        label: {
            text: `lon:${lon.toFixed(6)} lat:${lat.toFixed(6)}`+'\n' + `pitch:${DJIosdStore.dronePitch.toFixed(6)} roll:${DJIosdStore.droneRoll.toFixed(6)} yaw:${DJIosdStore.droneYaw.toFixed(6)}`,
            scale: 0.6,
            fillColor: Cesium.Color.WHITE,
            verticalOrigin: Cesium.VerticalOrigin.BOTTOM, // 文本在图标下方
            horizontalOrigin: Cesium.HorizontalOrigin.CENTER, // 文本水平居中
            heightReference: Cesium.HeightReference.RELATIVE_TO_GROUND,
            pixelOffset: new Cesium.Cartesian2(0, -32), // 根据图标大小调整偏移量，使文本显示在图标下方
        },
        show: true
    });
};
const createDockPoint = (i:number, lon:number, lat:number, viewer:any) => {
    if (isNaN(lon) || isNaN(lat)) {
            console.error('Invalid longitude or latitude:', lon, lat);
            return;
    } 

    const entityId = `dcok-${i}`;
    const entity = viewer.entities.getById(entityId);
    if (entity) {
        viewer.entities.remove(entity); // 移除现有的entity
    }

    // 使用Cartesian3.fromDegrees()方法将经纬度坐标转换为笛卡尔坐标
    const position = Cesium.Cartesian3.fromDegrees(lon, lat, 10);
    viewer.entities.add({
        position: position,
        billboard: {
            id: `dock-${i}`, // 设置唯一标识符
            // 图标图片的URL
            image: dock,
            // 图标的大小
            width: 32,
            height: 32,
            // 图标的颜色，可以设置为透明等
            color: Cesium.Color.WHITE.withAlpha(0.9),
            // 图标相对于位置的偏移量
            pixelOffset: new Cesium.Cartesian2(0, 0),
            // 图标是否随着相机的旋转而旋转
            alignedAxis: Cesium.Cartesian3.ZERO, // 默认为ZERO，即不旋转
            // 图标相对于地面的高度
            heightReference: Cesium.HeightReference.RELATIVE_TO_GROUND,
        },
        label: {
            text: `lon:${lon.toFixed(6)} lat:${lat.toFixed(6)}`+'\n' + `pitch:${DJIosdStore.dronePitch.toFixed(6)} roll:${DJIosdStore.droneRoll.toFixed(6)} yaw:${DJIosdStore.droneYaw.toFixed(6)}`,
            scale: 0.6,
            fillColor: Cesium.Color.WHITE,
            verticalOrigin: Cesium.VerticalOrigin.BOTTOM, // 文本在图标下方
            horizontalOrigin: Cesium.HorizontalOrigin.CENTER, // 文本水平居中
            heightReference: Cesium.HeightReference.RELATIVE_TO_GROUND,
            pixelOffset: new Cesium.Cartesian2(0, -32), // 根据图标大小调整偏移量，使文本显示在图标下方
        },
        show: true
    });
};
// 加载 3D Tiles 模型（修复 globe/skyBox 空值问题）
const load3DTiles = (viewer: Cesium.Viewer) => {
  // // 修复：先判断 globe/skyBox 是否存在，再设置 show
  // if (viewer.scene.globe) {
  //   viewer.scene.globe.show = false;
  // }
  // if (viewer.scene.skyBox) {
  //   viewer.scene.skyBox.show = false;
  // }
  // //设置背景为
  // viewer.scene.backgroundColor = Cesium.Color.fromCssColorString("#f0f2f5");

  try {
    tileset = new Cesium.Cesium3DTileset({
      url: 'http://127.0.0.1:8000/out/tileset.json',
    });

    viewer.scene.primitives.add(tileset);

    tileset.readyPromise
      .then(() => {
          // ========== 核心：模型贴地逻辑 ==========
        // 1. 获取模型包围球中心点（世界坐标）
        const modelCenter = tileset.boundingSphere.center;
        // 2. 将中心点转换为经纬度+高度（Cartographic）
        const cartographic = Cesium.Cartographic.fromCartesian(modelCenter);
        // 3. 模型当前高度（悬空高度）
        const modelHeight = cartographic.height;
        console.log('模型悬空高度：', modelHeight);

        // 4. 构建平移矩阵：沿Z轴向下平移modelHeight（抵消悬空）
        const translation = Cesium.Cartesian3.fromElements(0, 0, -modelHeight);
        const modelMatrix = Cesium.Matrix4.fromTranslation(translation);
        // 5. 应用平移矩阵到模型（实现贴地）
        tileset.modelMatrix = modelMatrix;
        const bbox = {
          minX: -327.923523,
          minY: -618.199554,
          minZ: -45.866165,
          maxX: 515.224319,
          maxY: 622.702148,
          maxZ: 68.141335
        };

        const planes = [
          new Cesium.ClippingPlane(new Cesium.Cartesian3(1, 0, 0), -bbox.minX),
          new Cesium.ClippingPlane(new Cesium.Cartesian3(-1, 0, 0), bbox.maxX),
          new Cesium.ClippingPlane(new Cesium.Cartesian3(0, 1, 0), -bbox.minY),
          new Cesium.ClippingPlane(new Cesium.Cartesian3(0, -1, 0), bbox.maxY),
          new Cesium.ClippingPlane(new Cesium.Cartesian3(0, 0, 1), -bbox.minZ),
          new Cesium.ClippingPlane(new Cesium.Cartesian3(0, 0, -1), bbox.maxZ)
        ];

        tileset.clippingPlanes = new Cesium.ClippingPlaneCollection({
          planes: planes,
          unionClippingRegions: true,
          edgeWidth: 0.0
        });

        viewer.zoomTo(tileset, new Cesium.HeadingPitchRange(
          0,
          Cesium.Math.toRadians(-30),
          tileset.boundingSphere.radius * 2
        ));
      })
      .catch((error) => {
        console.error('❌ 3D Tiles加载失败:', error);
        alert('模型加载失败，请检查 http://localhost:8000 是否运行');
      });
  } catch (error) {
    console.error('❌ 初始化错误:', error);
  }
};
// 绘制 GeoJSON 边界
const drawBoundary = (viewer: Cesium.Viewer, geojson: any, modelAlt: number) => {
  let coords = [];
  if (geojson.type === 'Feature' && geojson.geometry?.type === 'Polygon') {
    coords = geojson.geometry.coordinates[0] || [];
  }

  const validPoints = coords.filter(p => Array.isArray(p) && p.length >= 2 && !isNaN(p[0]) && !isNaN(p[1]));
  if (validPoints.length < 3) return;

  const points = validPoints.map(p => Cesium.Cartesian3.fromDegrees(p[0], p[1], modelAlt ));

  // 黄色边界线
  viewer.entities.add({
    polyline: {
      positions: points,
      width: 6,
      material: Cesium.Color.YELLOW,
      clampToGround: false
    }
  });

  // 半透明遮罩
  viewer.entities.add({
    polygon: {
      hierarchy: new Cesium.PolygonHierarchy(points),
      material: Cesium.Color.fromCssColorString("#0a122e").withAlpha(0.3),
      clampToGround: false,
      outline: false,
      height: modelAlt
    }
  });
};

// 应用模型裁剪
const applyClipping = (tileset: Cesium.Cesium3DTileset, geojson: any, modelAlt: number) => {
  try {
    let coords = [];
    if (geojson.type === 'Feature' && geojson.geometry?.type === 'Polygon') {
      coords = geojson.geometry.coordinates[0] || [];
    }

    const validLatLngs = coords.filter(p => Array.isArray(p) && p.length >= 2 && !isNaN(p[0]) && !isNaN(p[1]));
    if (validLatLngs.length < 3) {
      console.warn('⚠️ 有效边界点不足，跳过裁剪');
      return;
    }

    // 模型局部坐标系转换
    const modelCenter = tileset.boundingSphere.center;
    const enuToEcef = Cesium.Transforms.eastNorthUpToFixedFrame(modelCenter);
    const ecefToEnu = Cesium.Matrix4.inverseTransformation(enuToEcef, new Cesium.Matrix4());
    if (!ecefToEnu) {
      console.error('❌ 无法计算逆矩阵，裁剪失败');
      return;
    }

    // 裁剪平面集合
    const clippingPlanes = new Cesium.ClippingPlaneCollection({
      enabled: true,
      unionClippingRegions: true,
      edgeWidth: 1.0,
      edgeColor: Cesium.Color.RED
    });

    // 生成边界裁剪平面
    for (let i = 0; i < validLatLngs.length - 1; i++) {
      try {
        const [lng1, lat1] = validLatLngs[i];
        const [lng2, lat2] = validLatLngs[i + 1];

        if (lng1 === lng2 && lat1 === lat2) continue;

        // 经纬度转世界坐标
        const p1World = Cesium.Cartesian3.fromDegrees(lng1, lat1, modelAlt);
        const p2World = Cesium.Cartesian3.fromDegrees(lng2, lat2, modelAlt);

        // 转局部坐标
        const p1Local = Cesium.Matrix4.multiplyByPoint(ecefToEnu, p1World, new Cesium.Cartesian3());
        const p2Local = Cesium.Matrix4.multiplyByPoint(ecefToEnu, p2World, new Cesium.Cartesian3());

        // 计算线段向量
        const edgeVector = Cesium.Cartesian3.subtract(p2Local, p1Local, new Cesium.Cartesian3());
        if (Cesium.Cartesian3.equalsEpsilon(edgeVector, Cesium.Cartesian3.ZERO, Cesium.Math.EPSILON10)) continue;

        // 计算法向量
        const upVector = Cesium.Cartesian3.UNIT_Z;
        let normal = Cesium.Cartesian3.cross(edgeVector, upVector, new Cesium.Cartesian3());
        normal = Cesium.Cartesian3.normalize(normal, normal);

        if (!normal || Cesium.Cartesian3.equals(normal, Cesium.Cartesian3.ZERO)) continue;

        // 调整法向量方向
        const centerToPoint = Cesium.Cartesian3.subtract(p1Local, Cesium.Cartesian3.ZERO, new Cesium.Cartesian3());
        const dotProduct = Cesium.Cartesian3.dot(normal, centerToPoint);
        if (dotProduct > 0) {
          normal = Cesium.Cartesian3.negate(normal, normal);
        }

        // 创建裁剪平面
        const plane = Cesium.Plane.fromPointNormal(p1Local, normal);
        if (!plane || !plane.normal || isNaN(plane.distance)) continue;

        clippingPlanes.add(new Cesium.ClippingPlane(plane.normal, plane.distance));
      } catch (e) {
        console.log(`❌ [第${i}段] 处理失败：`, (e as Error).message);
        continue;
      }
    }

    // 应用裁剪
    if (clippingPlanes.length > 0) {
      tileset.clippingPlanes = clippingPlanes;
      viewer.value?.scene.requestRender();
      console.log('✅ 裁剪已成功应用到模型');
    } else {
      console.warn('⚠️ 无有效裁剪平面，跳过应用');
    }
  } catch (e) {
    console.error('❌ 裁剪函数执行失败：', (e as Error).message);
    throw e;
  }
};

// 初始化导航插件（延迟+容错）
const initNavigationPlugin = (viewerInstance: Cesium.Viewer) => {
  if (!viewerInstance || !viewerInstance.scene || !viewerInstance.camera) {
    console.warn('⚠️ Viewer 未就绪，跳过导航插件初始化');
    return;
  }

  try {
    const navOptions = {
      enableCompass: true,
      enableZoomControls: true,
      enableDistanceLegend: true,
      enableCompassOuterRing: true
    };
    navigationPlugin = new CesiumNavigation(viewerInstance, navOptions);
    console.log('✅ 导航插件初始化成功');
  } catch (e) {
    console.error('❌ 导航插件初始化失败：', (e as Error).message);
    // 降级方案：禁用距离图例（pick 错误的核心触发点）
    const navOptions = {
      enableCompass: true,
      enableZoomControls: true,
      enableDistanceLegend: false, // 关闭距离图例避免 pick 错误
      enableCompassOuterRing: true
    };
    navigationPlugin = new CesiumNavigation(viewerInstance, navOptions);
  }
};

// 态势感知 - 后端接口(https) 获取无人机及遥控器拓扑信息
var topologies = ref();

const getPliotAndDroneTopologies = async () => {
  topologies.value = await getTopologies();
};

getPliotAndDroneTopologies()
  .then(() => {
    console.log("态势感知", topologies.value);
    DJIosdStore.topologies = topologies.value
  })
  .catch((error) => {
    console.error("Failed to get topologies:", error);
  });

onBeforeUnmount(() => {
  window.clearInterval(refreshTimer)
  if (window.viewer === viewer.value) delete window.viewer
  // 销毁导航插件
  if (navigationPlugin && navigationPlugin.destroy) {
    navigationPlugin.destroy();
  }
  // 销毁 Cesium 实例，防止内存泄漏
  if (viewer.value) {
    viewer.value.destroy();
    viewer.value = null;
  }
  tileset = null;
});
</script>
<template>
  <div class="home-view">
    <div id="cesiumContainer" ref="cesiumContainer"></div>
    <!-- 无人机位置信息显示组件 -->
    <latlng class="home-location-strip" />
    <!-- <div class="tsa">
      <tsa />
    </div> -->
    <DashboardCards />
  </div>
</template>
<style scoped>
.home-view {
  position: relative;
  width: 100%;
  height: 100%;
  overflow: hidden;
  background:
    radial-gradient(circle at 56% 32%, color-mix(in srgb, var(--command-accent) 20%, transparent), transparent 38%),
    var(--command-background);
}

.home-view::before {
  content: '';
  position: absolute;
  inset: 0;
  z-index: 2;
  pointer-events: none;
  background:
    linear-gradient(180deg, color-mix(in srgb, var(--command-background) 34%, transparent) 0%, transparent 16%, transparent 74%, color-mix(in srgb, var(--command-background) 30%, transparent) 100%),
    linear-gradient(90deg, color-mix(in srgb, var(--command-background) 20%, transparent) 0%, transparent 12%, transparent 88%, color-mix(in srgb, var(--command-background) 20%, transparent) 100%);
}

#cesiumContainer {
  position: relative;
  width: 100%;
  height: 100%;
  background: var(--command-background);
}

#cesiumContainer :deep(.cesium-viewer),
#cesiumContainer :deep(.cesium-viewer-cesiumWidgetContainer),
#cesiumContainer :deep(.cesium-widget),
#cesiumContainer :deep(.cesium-widget canvas) {
  width: 100% !important;
  height: 100% !important;
}

#cesiumContainer :deep(.cesium-viewer-toolbar) {
  top: 14px !important;
  right: 344px !important;
}

#cesiumContainer :deep(.cesium-button),
#cesiumContainer :deep(.cesium-toolbar-button),
#cesiumContainer :deep(.cesium-navigation-help-button) {
  border: 1px solid color-mix(in srgb, var(--command-accent) 16%, transparent) !important;
  border-radius: 5px !important;
  background: color-mix(in srgb, var(--command-panel) 90%, transparent) !important;
  color: var(--command-muted) !important;
  box-shadow: none !important;
  fill: var(--command-muted) !important;
  transition: border-color 160ms ease, background 160ms ease;
}

#cesiumContainer :deep(.cesium-button:hover),
#cesiumContainer :deep(.cesium-toolbar-button:hover),
#cesiumContainer :deep(.cesium-navigation-help-button:hover) {
  border-color: color-mix(in srgb, var(--command-accent) 42%, transparent) !important;
  background: color-mix(in srgb, var(--command-accent-soft) 96%, transparent) !important;
  color: var(--command-text) !important;
  fill: var(--command-text) !important;
}

#cesiumContainer :deep(.cesium-viewer-bottom) {
  max-width:calc(100% - 16px);
}
@media(min-width:769px) {
  #cesiumContainer :deep(.compass),#cesiumContainer :deep(.navigation-controls) {
    margin-right:330px;
  }
}
@media(min-width:769px) and (max-width:1200px) {
  #cesiumContainer :deep(.cesium-viewer-toolbar) { right:310px !important; }
  #cesiumContainer :deep(.compass),#cesiumContainer :deep(.navigation-controls) { margin-right:300px; }
}
@media(min-width:769px) and (max-width:910px) {
  #cesiumContainer :deep(.cesium-viewer-toolbar) { right:12px !important; z-index:12; }
  .home-view :deep(.right-cards) { margin-top:44px; }
}

#cesiumContainer :deep(.cesium-navigation-help) {
  left: auto !important;
  right: 0 !important;
  width: 310px;
  max-width: calc(100vw - 44px);
  overflow-y: auto;
  border: 1px solid color-mix(in srgb, var(--command-accent) 18%, transparent);
  border-radius: 7px;
  background: color-mix(in srgb, var(--command-panel) 94%, transparent);
  color: var(--command-muted);
  box-shadow: 0 14px 30px color-mix(in srgb, var(--command-background) 28%, transparent);
  font-family: "Microsoft YaHei", "PingFang SC", Arial, sans-serif;
  font-size: 12px;
  backdrop-filter: blur(12px);
}

#cesiumContainer :deep(.cesium-navigation-help-instructions) {
  width: 100% !important;
  overflow: hidden;
  background: transparent;
  white-space: normal;
}

#cesiumContainer :deep(.cesium-navigation-help-name) {
  color: var(--command-text);
}

#cesiumContainer :deep(.cesium-navigation-help-example) {
  color: var(--command-muted);
}

#cesiumContainer :deep(.cesium-navigation-button) {
  border-color: color-mix(in srgb, var(--command-accent) 16%, transparent);
  background: color-mix(in srgb, var(--command-raised) 90%, transparent);
  color: var(--command-muted);
  box-shadow: none;
}

#cesiumContainer :deep(.cesium-navigation-button:hover) {
  border-color: color-mix(in srgb, var(--command-accent) 36%, transparent);
  background: color-mix(in srgb, var(--command-accent-soft) 96%, transparent);
}

#cesiumContainer :deep(.cesium-navigationHelpButton-wrapper) {
  overflow: visible !important;
}

.home-location-strip {
  right: auto !important;
  bottom: 18px !important;
  left: 50% !important;
  width: auto !important;
  min-width: 0 !important;
  max-width: calc(100% - 680px);
  min-height: 0 !important;
  padding: 9px 12px !important;
  display: grid !important;
  grid-template-columns: repeat(3, minmax(0, auto));
  gap: 5px 18px;
  border: 1px solid color-mix(in srgb, var(--command-accent) 16%, transparent);
  border-radius: 8px;
  background: color-mix(in srgb, var(--command-panel) 90%, transparent) !important;
  box-shadow: 0 12px 28px color-mix(in srgb, var(--command-background) 24%, transparent);
  color: var(--command-text) !important;
  opacity: 1 !important;
  transform: translateX(-50%);
  backdrop-filter: blur(12px);
}

.home-location-strip :deep(.latlngItem) {
  margin: 0;
  color: var(--command-muted);
  font-size: 12px;
  line-height: 1.5;
  white-space: nowrap;
}

@media (max-width: 1180px) {
  .home-location-strip {
    max-width: calc(100% - 600px);
    gap: 4px 12px;
  }

  .home-location-strip :deep(.latlngItem) {
    font-size: 11px;
  }
}

@media (max-width: 768px) {
  .home-view::before {
    background:
      linear-gradient(180deg, color-mix(in srgb, var(--command-background) 38%, transparent) 0%, transparent 18%, transparent 58%, color-mix(in srgb, var(--command-background) 16%, transparent) 100%);
  }

  #cesiumContainer :deep(.cesium-viewer-toolbar) {
    top: 10px !important;
    right: 10px !important;
  }

  #cesiumContainer :deep(.cesium-navigation-help) {
    top: 52px !important;
    right: 0 !important;
    width: 270px;
    max-width: calc(100vw - 44px);
    max-height: 112px;
    font-size: 11px;
  }

  .home-location-strip {
    top: 178px !important;
    right: 12px !important;
    bottom: auto !important;
    left: 12px !important;
    z-index: 9;
    width: auto !important;
    max-width: none;
    padding: 9px 11px !important;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 3px 10px;
    transform: none;
  }

  .home-location-strip :deep(.latlngItem) {
    overflow: hidden;
    font-size: 11px;
    text-overflow: ellipsis;
  }
}

.tsa{
  position: fixed;
  top: 64px;
  left:11.7%;
  width: 20%;
  height: 95%;
  background:color-mix(in srgb, var(--command-panel) 80%, transparent);
}
</style>
