<template>
  <div class="cesium-container">
    <div id="cesiumContainer" ref="cesiumContainer"></div>
     <el-button 
        type="primary" 
        @click="startDrawing"
        :disabled="isDrawing"
        style="position: absolute; top: 10px; right: 10px; z-index: 1000;"
      >
        {{ isDrawing ? '正在绘制...' : '绘制建筑底面' }}
      </el-button>
      <el-button 
        type="primary" 
        @click="handleClick"
        style="position: absolute; top: 45px; right: 10px; z-index: 1000;"
      >
        下载航线文件(kmz)
      </el-button>
    <!-- <div class="controls"> -->
      
      <div class="params">
        <FlightParamsPanel
          @generate-route="generateRoute"
          @start-flight="startFlight"
          @stop-flight="stopFlight"
          @set-reference="() => { ElMessage.info('请在地图上设置参考点'); }"
          :polygon-area="polygonArea"
          :length="routePointslength"
          :time="flytime"
          :points="pointnum"
        />
      </div>
    <!-- </div> -->
    
    <div class="route-info" v-if="routePreview">
      <p>航线长度: {{ routePreview.length.toFixed(2) }} 米</p>
      <p>预计时间: {{ routePreview.time.toFixed(1) }} 分钟</p>
      <p>航点数量: {{ routePreview.points }}</p>
    </div>

    <!-- 底部浮动操作条：绘制完多边形后显示，便于快速生成/开始/停止 -->
    <div class="action-bar" v-if="buildingPoints.length >= 3 || currentRoute">
      <el-button type="primary" @click="generateRoute" :disabled="buildingPoints.length < 3">生成航线</el-button>
      <el-button type="success" @click="startFlight" :disabled="!currentRoute || isFlying">开始飞行</el-button>
      <el-button type="warning" @click="stopFlight" :disabled="!isFlying">停止飞行</el-button>
      <div class="info">
        <span v-if="routePreview">预计时间: {{ flytime.toFixed(1) }} 分钟</span>
        <span v-if="routePreview"> 测区面积: {{ polygonArea.toFixed(2) }} 平方米</span>
        <span v-if="routePreview"> 航线长度: {{ routePointslength.toFixed(2) }} 米</span>
        <span v-if="routePreview"> 航点数: {{ pointnum }}</span>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted, computed } from 'vue';
import FlightParamsPanel from './FlightParamsPanel.vue';
import { useFlightStore } from './flightStore';
import * as Cesium from 'cesium';
import 'cesium/Build/Cesium/Widgets/widgets.css';
import { ElMessage } from 'element-plus';
import handleClick from '@/utils/Generator/getbuildingKMZ.js';
// import { ar } from 'element-plus/es/locale';
import { area } from '@turf/turf';
// 设置cesium的token
Cesium.Ion.defaultAccessToken =
   (import.meta.env.VITE_CESIUM_TOKEN_4 || '');

// 响应式数据
const cesiumContainer = ref(null);
const viewer = ref(null);
const buildingPoints = ref([]);
const buildingEntity = ref(null);
const routeEntity = ref(null);
const droneEntity = ref(null); // 无人机实体
const isDrawing = ref(false);
const isFlying = ref(false); // 是否正在飞行
// const buildingHeight = ref(100);
// 添加测区高度的计算属性
const areaTopHeight = computed({ get: () => store.areaTopHeight, set: (v) => store.setAreaTopHeight(v) });
const areaBottomHeight = computed({ get: () => store.areaBottomHeight, set: (v) => store.setAreaBottomHeight(v) });
const store = useFlightStore();
const distance = computed({ get: () => store.distance, set: (v) => store.setDistance(v) });
const gsd = computed({ get: () => store.gsd, set: (v) => store.setGsd(v) });
const flySpeed = computed({ get: () => store.flySpeed, set: (v) => store.setFlySpeed(v) }); // 飞行速度(m/s)
const routePreview = ref(null);
const currentRoute = ref(null); // 当前航线数据
const drawingEntities = ref([]); // 用于跟踪绘制过程中的临时实体
let drawingHandler = null; // 保存事件处理器引用
let flightInterval = null; // 飞行定时器
let currentWaypointIndex = 0; // 当前航点索引
//传递数据
const polygonArea = ref(0);
const routePointslength = ref();
const flytime = ref(0);
const pointnum = ref(0);


// 初始化Cesium
const initCesium = () => {
  viewer.value = new Cesium.Viewer('cesiumContainer', {
    terrainProvider: Cesium.createWorldTerrain(),
    baseLayerPicker: false,
    fullscreenButton: false,
    geocoder: false,
    homeButton: false,
    infoBox: false,
    sceneModePicker: false,
    selectionIndicator: false,
    timeline: false,
    navigationHelpButton: false,
    animation: false
  });

  viewer.value.camera.flyTo({
    destination: Cesium.Cartesian3.fromDegrees(115.8231179, 28.7242357, 5000)
  });
  
  // 启用地形拾取
  viewer.value.scene.globe.depthTestAgainstTerrain = true;
  
  // 初始化无人机模型（隐藏状态）
  loadDroneModel(true);
};

// 清除绘制过程中的临时实体
const clearDrawingEntities = () => {
  drawingEntities.value.forEach(entity => {
    viewer.value.entities.remove(entity);
  });
  drawingEntities.value = [];
};

// 获取点击位置的坐标（带备选方案）
const getClickPosition = (movement) => {
  // 首先尝试从地形或模型上拾取
  let cartesian = viewer.value.scene.pickPosition(movement.position);
  
  // 如果失败，尝试从椭球上拾取
  if (!cartesian) {
    cartesian = viewer.value.scene.camera.pickEllipsoid(
      movement.position, 
      Cesium.Ellipsoid.WGS84
    );
  }
  
  return cartesian;
};

// 计算方位角
const computeBearing = (lat1, lon1, lat2, lon2) => {
  const dLon = lon2 - lon1;
  const y = Math.sin(dLon) * Math.cos(lat2);
  const x = Math.cos(lat1) * Math.sin(lat2) - 
            Math.sin(lat1) * Math.cos(lat2) * Math.cos(dLon);
  return Math.atan2(y, x);
};

// 确保返回值为弧度
const offsetPoint = (lat, lon, bearing, distance) => {
  const R = 6371000;
  const d = distance / R;

  const newLat = Math.asin(
    Math.sin(lat) * Math.cos(d) +
    Math.cos(lat) * Math.sin(d) * Math.cos(bearing)
  );
  const newLon = lon + Math.atan2(
    Math.sin(bearing) * Math.sin(d) * Math.cos(lat),
    Math.cos(d) - Math.sin(lat) * Math.sin(newLat)
  );

  return [newLon, newLat];
};

// 计算两点间距离（经纬度，弧度）
const distanceBetween = (lat1, lon1, lat2, lon2) => {
  const R = 6371000;
  const dLat = lat2 - lat1;
  const dLon = lon2 - lon1;
  
  const a = Math.sin(dLat/2) * Math.sin(dLat/2) +
            Math.cos(lat1) * Math.cos(lat2) * 
            Math.sin(dLon/2) * Math.sin(dLon/2);
  const c = 2 * Math.atan2(Math.sqrt(a), Math.sqrt(1-a));
  
  return R * c;
};

// 计算航线长度
const calculateRouteLength = (points) => {
  if (points.length < 2) return 0;
  
  let total = 0;
  for (let i = 1; i < points.length; i++) {
    const p1 = points[i-1];
    const p2 = points[i];
    
    // 计算水平距离
    const horizontalDist = distanceBetween(p1[1], p1[0], p2[1], p2[0]);
    
    // 计算垂直距离
    const verticalDist = Math.abs(p2[2] - p1[2]);
    
    // 计算3D距离
    total += Math.sqrt(horizontalDist * horizontalDist + verticalDist * verticalDist);
  }
  return total;
};

const generateGeometryRoute = () => {
  if (buildingPoints.value.length < 3) return null;

  const routePoints = [];
  const heightStep = 4; // 高度步长
  const heightMin = areaBottomHeight.value;
  const heightMax = areaTopHeight.value;
  
  // 计算多边形面积
  polygonArea.value = area({
    type: 'Polygon',
    coordinates: [[
      // 多边形顶点坐标数组（经纬度，度）
      ...buildingPoints.value.map(p => [Cesium.Math.toDegrees(p[0]), Cesium.Math.toDegrees(p[1])]),
      // 闭合多边形：首尾点必须相同
      [Cesium.Math.toDegrees(buildingPoints.value[0][0]), Cesium.Math.toDegrees(buildingPoints.value[0][1])]
    ]]
  });
  
  // 计算多边形质心（经度/纬度，弧度）
  let sumLon = 0, sumLat = 0;
  for (let i = 0; i < buildingPoints.value.length; i++) {
    sumLon += buildingPoints.value[i][0];
    sumLat += buildingPoints.value[i][1];
  }
  const centroidLon = sumLon / buildingPoints.value.length; // 质心经度（弧度）
  const centroidLat = sumLat / buildingPoints.value.length; // 质心纬度（弧度）
  
  // 计算环绕半径：多边形顶点到质心的最大距离加上安全距离
  let maxRadius = 0;
  const safetyDistance = 5; // 安全距离（米）
  for (let i = 0; i < buildingPoints.value.length; i++) {
    const radius = distanceBetween(centroidLat, centroidLon, buildingPoints.value[i][1], buildingPoints.value[i][0]);
    maxRadius = Math.max(maxRadius, radius);
  }
  const orbitRadius = maxRadius + safetyDistance; // 最终环绕半径
  
  // 每层的航点数量
  const pointsPerLayer = 24; // 每层24个点，形成平滑圆形
  
  // 生成螺旋上升的圆形航线
  for (let h = heightMin; h <= heightMax; h += heightStep) {
    // 生成当前高度层的圆形航线点
    for (let i = 0; i < pointsPerLayer; i++) {
      const angle = (i / pointsPerLayer) * 2 * Math.PI; // 当前点角度
      
      // 生成圆形航线点
      const point = offsetPoint(centroidLat, centroidLon, angle, orbitRadius);
      
      // 添加到航线点列表（经度、纬度、高度）
      routePoints.push([point[0], point[1], h]);
    }
  }

  // 计算航线信息
  routePointslength.value = calculateRouteLength(routePoints);
  flytime.value = routePointslength.value / flySpeed.value / 60;
  pointnum.value = routePoints.length;

  return {
    polygonArea: polygonArea.value,
    coordinates: routePoints,
    length: routePointslength.value,
    time: flytime.value,
    points: pointnum.value
  };
};

// 同一高度的点按水平顺序排列
const sortHorizontalPoints = (points) => {
  if (points.length < 2) return points;
  
  // 基于建筑的边顺序来排序点
  const sortedPoints = [];
  const unprocessedPoints = [...points];
  
  // 找到起始点
  let currentPoint = unprocessedPoints[0];
  sortedPoints.push(currentPoint);
  unprocessedPoints.splice(0, 1);
  
  // 依次找到最近的点
  while (unprocessedPoints.length > 0) {
    let closestPoint = null;
    let minDistance = Infinity;
    
    for (let i = 0; i < unprocessedPoints.length; i++) {
      const distance = distanceBetween(
        currentPoint[1], currentPoint[0], 
        unprocessedPoints[i][1], unprocessedPoints[i][0]
      );
      
      if (distance < minDistance) {
        minDistance = distance;
        closestPoint = i;
      }
    }
    
    if (closestPoint !== null) {
      sortedPoints.push(unprocessedPoints[closestPoint]);
      currentPoint = unprocessedPoints[closestPoint];
      unprocessedPoints.splice(closestPoint, 1);
    } else {
      break;
    }
  }
  
  return sortedPoints;
};

// 开始绘制建筑底面
const startDrawing = () => {
  if (isDrawing.value) return;
  
  isDrawing.value = true;
  buildingPoints.value = [];
  clearDrawingEntities();
  
  // 确保之前的处理器已被销毁
  if (drawingHandler) {
    drawingHandler.destroy();
  }
  
  drawingHandler = new Cesium.ScreenSpaceEventHandler(viewer.value.scene.canvas);
  
  // 添加左键点击事件
  drawingHandler.setInputAction((movement) => {
    const cartesian = getClickPosition(movement);
    if (!cartesian) {
      ElMessage.warning('无法获取点击位置，请尝试在有地形的区域点击');
      return;
    }
    
    const cartographic = Cesium.Cartographic.fromCartesian(cartesian);
    
    // 保存为弧度值
    buildingPoints.value.push([
      cartographic.longitude,
      cartographic.latitude,
      cartographic.height || 0
    ]);
    
    // 为每个点添加视觉标记
    const pointEntity = viewer.value.entities.add({
      position: cartesian,
      point: {
        pixelSize: 10,
        color: Cesium.Color.RED,
        outlineColor: Cesium.Color.WHITE,
        outlineWidth: 2
      }
    });
    drawingEntities.value.push(pointEntity);
    
    // 更新绘制中的多边形
    updateDrawingPreview();
  }, Cesium.ScreenSpaceEventType.LEFT_CLICK);
  
  // 添加右键点击事件
  drawingHandler.setInputAction(() => {
    isDrawing.value = false;
    clearDrawingEntities();
    updateBuilding();
    if (drawingHandler) {
      drawingHandler.destroy();
      drawingHandler = null;
    }
  }, Cesium.ScreenSpaceEventType.RIGHT_CLICK);
  
  ElMessage.info('开始绘制：左键点击添加点，右键点击结束绘制');
};

// 更新绘制预览
const updateDrawingPreview = () => {
  // 清除之前的预览线和多边形
  const previewEntities = drawingEntities.value.filter(entity => 
    entity.polyline || entity.polygon
  );
  previewEntities.forEach(entity => {
    viewer.value.entities.remove(entity);
    drawingEntities.value = drawingEntities.value.filter(e => e !== entity);
  });
  
  if (buildingPoints.value.length < 2) return;
  
  const positions = buildingPoints.value.map(p => 
    Cesium.Cartesian3.fromRadians(p[0], p[1], p[2])
  );
  
  // 添加临时连线
  const lineEntity = viewer.value.entities.add({
    polyline: {
      positions: positions,
      width: 2,
      material: Cesium.Color.YELLOW
    }
  });
  drawingEntities.value.push(lineEntity);
  
  // 如果有3个或更多点，添加多边形预览
  if (buildingPoints.value.length >= 3) {
    const polygonEntity = viewer.value.entities.add({
      polygon: {
        hierarchy: new Cesium.PolygonHierarchy(positions),
        material: Cesium.Color.BLUE.withAlpha(0.2),
        outline: true,
        outlineColor: Cesium.Color.BLUE,
        outlineWidth: 2
      }
    });
    drawingEntities.value.push(polygonEntity);
  }
};

// 更新建筑模型
const updateBuilding = () => {
  if (buildingEntity.value) {
    viewer.value.entities.remove(buildingEntity.value);
  }
  
  if (buildingPoints.value.length >= 3) {
    const positions = buildingPoints.value.map(p => 
      Cesium.Cartesian3.fromRadians(p[0], p[1], areaBottomHeight.value)
    );
    
    buildingEntity.value = viewer.value.entities.add({
      id: 'building',
      polygon: {
        hierarchy: new Cesium.PolygonHierarchy(positions),
        height: areaTopHeight.value - areaBottomHeight.value,
        material: Cesium.Color.BLUE.withAlpha(0.3),
        outline: true,
        outlineColor: Cesium.Color.BLUE
      }
    });
    
    updateRoute();
  } else if (buildingPoints.value.length > 0) {
    ElMessage.warning('请至少绘制3个点以形成多边形');
  }
};

// 更新航线预览
const updateRoute = () => {
  if (routeEntity.value) {
    viewer.value.entities.remove(routeEntity.value);
  }
  
  if (buildingPoints.value.length >= 3) {
    const routeData = generateGeometryRoute();
    if (routeData) {
      routePreview.value = {
        polygonArea: routeData.polygonArea,
        length: routeData.length,
        time: routeData.time,
        points: routeData.points
      };
      
    }
  }
};

// 生成航线
const generateRoute = () => {
  if (buildingPoints.value.length < 3) {
    ElMessage.error('请至少绘制3个点形成多边形');
    return;
  }
  
  if (distance.value < 3 || distance.value > 15) {
    ElMessage.error('距立面距离应在3-15米之间');
    return;
  }
  
  const routeData = generateGeometryRoute();
  if (routeData) {
    renderRoute(routeData);
    
    routePreview.value = {
      length: routeData.length,
      time: routeData.time,
      points: routeData.points
    };
    
    // 保存当前航线数据
    currentRoute.value = routeData;
    // 将弧度坐标转换为 WGS84（度）并存入 flight store
    try {
      const wgs84Coords = routeData.coordinates.map((c) => [
        Cesium.Math.toDegrees(c[0]),
        Cesium.Math.toDegrees(c[1]),
        c[2]
      ] );
      store.setRouteWgs84(wgs84Coords);
    } catch (e) {
      console.error('保存 WGS84 坐标失败', e);
    }
    console.log('✅ 航线数据:', routeData);
    ElMessage.success('航线生成成功!');
  }
};

// 渲染航线
const renderRoute = (routeData) => {
  if (routeEntity.value) {
    viewer.value.entities.remove(routeEntity.value);
  }
  
  const positions = routeData.coordinates.map(coord => 
    Cesium.Cartesian3.fromRadians(coord[0], coord[1], coord[2])
  );
  
  routeEntity.value = viewer.value.entities.add({
    id: 'flight-route',
    name: '巡检航线',
    polyline: {
      positions: positions,
      width: 3,
      material: new Cesium.PolylineDashMaterialProperty({
        dashLength: 5,
        color: Cesium.Color.GREEN
      })
    }
  });
  
  // 添加航点标记
  routeData.coordinates.forEach((coord, index) => {
    if (index % 5 === 0) { // 每隔5个点显示一个标记
      viewer.value.entities.add({
        position: Cesium.Cartesian3.fromRadians(coord[0], coord[1], coord[2]),
        point: {
          pixelSize: 5,
          color: Cesium.Color.YELLOW
        }
      });
    }
  });
  
  const center = calculateCenter(routeData.coordinates);
  viewer.value.camera.flyTo({
    destination: Cesium.Cartesian3.fromRadians(
      center[0],
      center[1],
      (areaTopHeight.value - areaBottomHeight.value) * 1.5
    ),
    duration: 2.0
  });
};

// 计算中心点
const calculateCenter = (points) => {
  if (points.length === 0) return [0, 0, 0];
  
  let sumLon = 0, sumLat = 0, sumHeight = 0;
  for (const p of points) {
    sumLon += p[0];
    sumLat += p[1];
    sumHeight += p[2];
  }
  
  return [
    sumLon / points.length,
    sumLat / points.length,
    sumHeight / points.length
  ];
};

// 开始飞行
const startFlight = () => {
  if (!currentRoute.value || currentRoute.value.coordinates.length < 2) {
    ElMessage.error('请先生成有效航线');
    return;
  }

  if (flightInterval) {
    clearInterval(flightInterval);
    flightInterval = null;
  }

  isFlying.value = true;
  currentWaypointIndex = 0;

  // 确保无人机实体存在并显示
  if (!droneEntity.value) {
    loadDroneModel(false);
  } else if (droneEntity.value.model) {
    droneEntity.value.model.show = true;
  }

  // 设置初始位置
  const firstPoint = currentRoute.value.coordinates[0];
  const initialPosition = Cesium.Cartesian3.fromRadians(
    firstPoint[0],
    firstPoint[1],
    firstPoint[2]
  );
  droneEntity.value.position = initialPosition;

  // 让相机跟踪无人机（便于观察）
  try {
    viewer.value.trackedEntity = droneEntity.value;
  } catch (e) {}

  const waypoints = currentRoute.value.coordinates.map(coord =>
    Cesium.Cartesian3.fromRadians(coord[0], coord[1], coord[2])
  );

  let currentPointIndex = 0;
  let segmentElapsed = 0;
  const tick = 16 / 1000;

  flightInterval = setInterval(() => {
    if (!isFlying.value) return;

    if (currentPointIndex >= waypoints.length - 1) {
      clearInterval(flightInterval);
      flightInterval = null;
      isFlying.value = false;
      if (droneEntity.value && droneEntity.value.model) droneEntity.value.model.show = false;
      try { viewer.value.trackedEntity = null; } catch (e) {}
      ElMessage.success('飞行完成!');
      return;
    }

    const startPoint = waypoints[currentPointIndex];
    const endPoint = waypoints[currentPointIndex + 1];

    const segmentDist = Cesium.Cartesian3.distance(startPoint, endPoint);
    const timeToFly = segmentDist / flySpeed.value;

    segmentElapsed += tick;
    const ratio = Math.min(1.0, timeToFly > 0 ? (segmentElapsed / timeToFly) : 1.0);

    const newPosition = Cesium.Cartesian3.lerp(
      startPoint,
      endPoint,
      ratio,
      new Cesium.Cartesian3()
    );

    droneEntity.value.position = newPosition;

    const startCarto = Cesium.Ellipsoid.WGS84.cartesianToCartographic(startPoint);
    const endCarto = Cesium.Ellipsoid.WGS84.cartesianToCartographic(endPoint);
    const heading = computeBearing(startCarto.latitude, startCarto.longitude, endCarto.latitude, endCarto.longitude);
    const orientation = Cesium.Transforms.headingPitchRollQuaternion(
      newPosition,
      new Cesium.HeadingPitchRoll(heading, 0, 0)
    );
    droneEntity.value.orientation = orientation;

    if (ratio >= 1.0) {
      currentPointIndex++;
      segmentElapsed = 0;
    }
  }, 16);
};

// 加载无人机模型
const loadDroneModel = (hide = false) => {
  const droneModelPath = new URL('public/static/DJIGTFB/changed.gltf', import.meta.url).href;

  // 移除已有的实体和调试点
  if (droneEntity.value) {
    viewer.value.entities.remove(droneEntity.value);
  }
  const existingDebug = viewer.value.entities.getById && viewer.value.entities.getById('drone-debug-point');
  if (existingDebug) viewer.value.entities.remove(existingDebug);

  // 初始化位置（根据需要调整高度）
  const initPos = Cesium.Cartesian3.fromDegrees(116.397428, 39.90923, 100);

  // 创建无人机实体：放大模型、降低 minimumPixelSize、防止被过度裁剪
  droneEntity.value = viewer.value.entities.add({
    position: initPos,
    model: {
      uri: droneModelPath,
      scale: 8.0,               // 调试时放大，必要时调整
      minimumPixelSize: 0.1,     // 避免过大导致不可见
      maximumScale: 1,
      show: !hide
    },
    // 将实体高度相对于地形，可改为 NONE 视情况
    heightReference: Cesium.HeightReference.RELATIVE_TO_GROUND,
    orientation: Cesium.Transforms.headingPitchRollQuaternion(initPos, new Cesium.HeadingPitchRoll(0, 0, 0))
  });

  // 调试点：确保实体确实在该位置可见
  viewer.value.entities.add({
    id: 'drone-debug-point',
    position: initPos,
    point: {
      pixelSize: 10,
      color: Cesium.Color.ORANGE,
      outlineColor: Cesium.Color.WHITE,
      outlineWidth: 2,
      show: !hide
    }
  });

  // 尝试使用速度朝向（移动时生效）
  try {
    droneEntity.value.orientation = new Cesium.VelocityOrientationProperty(droneEntity.value.position);
  } catch (e) {
    // 忽略兼容性问题
  }
};
// 停止飞行
const stopFlight = () => {
  isFlying.value = false;
  if (flightInterval) {
    clearInterval(flightInterval);
    flightInterval = null;
  }

  // 隐藏无人机模型
  if (droneEntity.value && droneEntity.value.model) {
    droneEntity.value.model.show = false;
  }
};

const sortLayerBySnake = (points) => {
  if (points.length <= 1) return points;

  // 1. 先按纬度（y）分组，找到最左边和最右边的点
  const sortedByLat = points.sort((a, b) => a[1] - b[1]);

  // 2. 分成两列：奇数行和偶数行（模拟蛇形）
  const oddRows = [];
  const evenRows = [];

  for (let i = 0; i < sortedByLat.length; i++) {
    if (i % 2 === 0) {
      oddRows.push(sortedByLat[i]);
    } else {
      evenRows.push(sortedByLat[i]);
    }
  }

  // 3. 奇数行正序，偶数行倒序
  oddRows.sort((a, b) => a[0] - b[0]); // 经度升序
  evenRows.sort((a, b) => b[0] - a[0]); // 经度降序

  // 4. 合并：奇数行 + 偶数行
  return [...oddRows, ...evenRows];
};
// 组件挂载
onMounted(() => {
  initCesium();
});

// 组件卸载
onUnmounted(() => {
  stopFlight();
  if (drawingHandler) {
    drawingHandler.destroy();
  }
  if (viewer.value) {
    viewer.value.destroy();
  }
});
</script>

<style scoped>
.cesium-container {
  position: relative;
  width: 100%;
  height: 100%;
  border: 1px solid #ddd;
  border-radius: 4px;
  overflow: hidden;
}
#cesiumContainer{
  width: 100%;
  height: 100%;
}
.controls {
  position: absolute;
  top: 0;
  left: 0;
  background: rgba(255, 255, 255, 0.8);
  padding: 10px;
  border-radius: 4px;
  z-index: 100;
  box-shadow: 0 2px 6px rgba(0,0,0,0.1);
}

.params {
  height: 100%;
  margin-top: 0;
  display: flex;
  gap: 10px;
  flex-wrap: wrap;
  width: 360px;
}

.route-info {
  position: absolute;
  bottom: 10px;
  left: 10px;
  background: rgba(0, 0, 0, 0.5);
  color: white;
  padding: 5px 10px;
  border-radius: 4px;
  z-index: 100;
  box-shadow: 0 2px 6px rgba(0,0,0,0.3);
}

.action-bar{
  position: absolute;
  left: 400px;
  bottom: 10px;
  display:flex;
  gap:8px;
  align-items:center;
  background: rgba(255,255,255,0.92);
  padding:8px 12px;
  border-radius:8px;
  z-index:1200;
  box-shadow:0 4px 12px rgba(0,0,0,0.2);
}
.action-bar .info{color:#333;margin-left:8px;font-size:13px}
</style>