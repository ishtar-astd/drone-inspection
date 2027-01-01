<template>
  <div class="map-container" :class="{ planning: inspection }">
    <!-- 地图容器 -->
    <div ref="mapContainer" class="map-view"></div>
    <!-- 加载状态提示 -->
    <div v-if="isLoading" class="loading-overlay">
      <div class="loading-spinner">
        <el-progress type="circular" :width="40" :stroke-width="3"></el-progress>
        <p>地图加载中...</p>
      </div>
    </div>
    <div v-else-if="!isMapReady || basemapStatus !== 'ready'" class="basemap-feedback" role="status">
      <span v-if="!isMapReady">地图组件加载失败，请刷新页面重试。</span>
      <span v-else-if="basemapStatus === 'loading'">正在加载底图…</span>
      <span v-else>底图加载失败，请检查网络后重试。</span>
      <el-button v-if="isMapReady && basemapStatus === 'error'" size="small" @click="loadBasemap">重试底图</el-button>
    </div>
    <div class="draw-controls">
      <div class="control-group">
        <!-- 绘制点按钮 -->
        <el-tooltip content="绘制点" placement="left">
          <el-button type="primary" :icon="activeTool === 'point' ? CircleClose : CirclePlus"
            @click="toggleTool('point')" :disabled="!isMapReady || isEditing || isOperationActive" :loading="isLoading"
            class="icon-btn" />
        </el-tooltip>
        <el-tooltip content="绘制折线" placement="left">
          <el-button type="primary" :icon="activeTool === 'polyline' ? CircleClose : More"
            @click="toggleTool('polyline')" :disabled="!isMapReady || isEditing || isOperationActive"
            :loading="isLoading" class="icon-btn" />
        </el-tooltip>
        <el-tooltip content="绘制多边形" placement="left">
          <el-button type="primary" :icon="activeTool === 'polygon' ? CircleClose : Grid" @click="toggleTool('polygon')"
            :disabled="!isMapReady || isEditing || isOperationActive" :loading="isLoading" class="icon-btn" />
        </el-tooltip>
      </div>
      <div class="control-group">
        <!-- 编辑按钮 -->
        <el-tooltip :content="isEditing ? '退出编辑' : '编辑图形'" placement="left">
          <el-button type="primary" :icon="Edit" @click="toggleEditMode"
            :disabled="!isMapReady || !hasGraphics || activeTool || isOperationActive" :loading="isLoading"
            class="icon-btn" />
        </el-tooltip>

        <el-tooltip content="加载建筑巡检区" placement="left">
          <el-button type="primary" :icon="TurnOff" @click="loadDangerArea" :disabled="!isMapReady" class="icon-btn" />
        </el-tooltip>

        <el-tooltip content="展示流数据" placement="left">
          <el-button type="primary" :icon="VideoCamera" @click="showLivestream" :disabled="!isMapReady"
            class="icon-btn" aria-label="展示流数据"/>
        </el-tooltip>
        <!-- 用 Teleport 把面板挂到 body 下 -->
        <Teleport to="body">
          <div v-show="panelVisible" id="streamPanel" class="stream-panel">
            <div class="panel-close" @click="hidePanel">×</div>
            <div id="streamsGrid" class="streams-grid"></div>
          </div>
        </Teleport>

        <!-- 正射影像图层显示/隐藏按钮 -->
        <el-tooltip :content="isImageryLayerVisible ? '隐藏正射影像' : '显示正射影像'" placement="left">
          <el-button type="primary" :icon="Grid" @click="toggleImageryLayer" :disabled="!isMapReady" class="icon-btn" />
        </el-tooltip>

        <!-- 清除按钮 -->
        <el-tooltip content="清除所有图形" placement="left">
          <el-button type="warning" :icon="Delete" @click="clearAllGraphics"
            :disabled="!hasGraphics || isLoading || isOperationActive" class="icon-btn danger" />
        </el-tooltip>


      </div>
    </div>

    <!-- 编辑提示 -->
    <div v-if="isEditing" class="edit-tips">
      <div class="tips-header">
        <span class="tips-icon">💡</span>
        <h4>编辑模式指南</h4>
      </div>
      <ul class="tips-list">
        <li>单击图形进入外接矩形编辑模式</li>
        <li>单击边界进入顶点编辑模式</li>
        <li>点击灰色点可添加新顶点</li>
        <li>选中蓝色点(变白色)按Delete删除顶点</li>
      </ul>
    </div>

    <!-- 右下角信息卡 -->
    <div v-if="inspection && isMapReady && !isEditing" class="map-instruction" role="status">
      {{ activeTool === 'point' ? '单击地图标记位置' : activeTool ? '单击添加顶点，双击完成绘制' :
        points.length ? '航线规划完成' : '绘制航线，或圈选范围生成巡检航线' }}
    </div>
    <div v-else-if="!inspection" class="info-card">
      <el-button v-if="inspectionGraphic" type="primary" style="width:100%;margin-bottom:8px"
        :disabled="isOperationActive || isLoading" @click="previewInspection">模拟违建巡检</el-button>
      <div class="info-item">
        <span class="info-label">图形总数:</span>
        <span class="info-value">{{ graphicCount }}</span>
      </div>
      <div class="info-item" v-if="activeTool">
        <span class="info-label">当前操作:</span>
        <span class="info-value">绘制{{ getGraphicTypeName(activeTool) }}</span>
      </div>
      <div class="info-item" v-if="isEditing">
        <span class="info-label">状态:</span>
        <span class="info-value">编辑模式</span>
      </div>
      <div class="info-item" v-if="lineStore.lineLength">
        <span class="info-label">航线长度:</span>
        <span class="info-value">{{ lineStore.lineLength.toFixed(2) }} 公里</span>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, shallowRef, onMounted, onUnmounted, computed, watch } from 'vue';
import { useRouter } from 'vue-router'
import { fromDrawing, queueFlight } from '../../inspectionFlight'
import { inspectionQuery, points, sketch } from '../../inspectionSession'
import { createInspectionSketch } from './inspectionSketch'
const props = defineProps({ inspection:Boolean })
let survey
function beginInspection(tool = 'polygon') {
  if (!survey || isLoading.value) return ElMessage.info('请等待地图加载完成')
  if (activeTool.value) instances.sketchViewModel.cancel()
  activeTool.value = ''
  toggleTool(tool)
}
function updateInspection(graphic) {
  inspectionGraphic.value = graphic
  activeTool.value = ''
  isEditing.value = false
  try {
    survey.planGraphic(graphic)
    ElMessage.success('航线规划完成')
  } catch (e) {
    survey.clear()
    ElMessage.warning(e.message)
  }
  updateGraphicCount()
}
defineExpose({ previewInspection, beginInspection })
import { loadModules } from 'esri-loader';
import { ElButton, ElProgress, ElMessage, ElTooltip } from 'element-plus';
import { useDangerAreaStore } from '@/store/editOrOnduty/dangerArea';
import useLineStore from '@/store/editOrOnduty/line';

// 导入Element Plus图标
import {
  CirclePlus, CircleClose, More, Grid,
  Edit, Delete,
  TurnOff, VideoCamera,
} from '@element-plus/icons-vue';
import { gcj02towgs84 } from '@/vendors/coordtransform';


// 基础状态与引用管理
const mapContainer = ref(null);
const instances = {
  mapView: null,
  map: null,
  graphicsLayer: null,
  sketch: null,       // Sketch组件实例
  sketchViewModel: null // Sketch视图模型
};
const modules = {};   // ArcGIS模块缓存
const lineStore = useLineStore();
const dangerAreaStore = useDangerAreaStore();
let dangerArea = [];

// 响应式状态
const isLoading = ref(true);       // 地图加载中
const isMapReady = ref(false);     // 地图是否就绪
const basemapStatus = ref('loading');
let basemapRequest = null;
let graphicCountTimer;
let mounted = true;
const isEditing = ref(false);      // 编辑模式状态
const activeTool = ref('');        // 当前激活的绘制工具
const graphicCount = ref(0);       // 图形数量
const router = useRouter()
const inspectionGraphic = shallowRef(null)
async function previewInspection() {
  try {
    if (props.inspection) {
      if (isOperationActive.value || activeTool.value) return ElMessage.info('请先双击结束绘制')
      if (!points.value.length) return ElMessage.warning('请先绘制巡检范围')
      queueFlight(points.value.map(p => ({ ...p, height: Number(lineStore.globalRouteHeight) || 100 })))
      return router.push({name:'Line',query:inspectionQuery})
    }
    let geometry = inspectionGraphic.value?.geometry?.clone()
    if (!geometry) throw new Error('请先绘制折线或多边形')
    if (!geometry.spatialReference) geometry.spatialReference = instances.mapView.spatialReference
    if (geometry.spatialReference.wkid !== 4326) {
      if (!modules.projection.isLoaded()) await modules.projection.load()
      geometry = modules.projection.project(geometry, { wkid: 4326 })
    }
    const polygon = geometry?.type === 'polygon'
    const parts = polygon ? geometry.rings : geometry?.paths
    if (parts?.length !== 1) throw new Error('请使用单条折线或无孔的单个多边形')
    queueFlight(fromDrawing(parts[0], polygon, Number(lineStore.globalRouteHeight) || 100))
    router.push({ name:'Line', query:inspectionQuery })
  } catch (error) {
    ElMessage.warning(error.message || '航线转换失败，请重新绘制')
  }
}
const isOperationActive = ref(false); // 是否有活跃的操作（绘制/编辑中）
const isImageryLayerVisible = ref(false); // 影像图层可见性状态
let wmsLayer = null; // WMS图层引用
// 计算属性 - 检查是否有图形
const hasGraphics = computed(() => {
  return graphicCount.value > 0;
});

// 地图配置
const MAP_CONFIG = {
  center: props.inspection ? [115.823301,28.7140613] : [115.827196, 28.72268],  // 初始中心点
  zoom: props.inspection ? 17 : 15                         // 初始缩放级别
};

function createImageryBasemap() {
  const layer = new modules.TileLayer({
    title: 'Esri World Imagery',
    url: 'https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer'
  });
  return new modules.Basemap({ title: '卫星影像', baseLayers: [layer] });
}

function createTiandituBasemap() {
    const tiandituLayer = new modules.WebTileLayer({
      urlTemplate: "http://t{subDomain}.tianditu.gov.cn/DataServer?T=vec_w&x={col}&y={row}&l={level}&tk=" + (import.meta.env.VITE_TDT_KEY || ''),
      subDomains: ["0", "1", "2", "3", "4", "5", "6", "7"],
      title: "Tianditu Basemap"
    });
    // 添加天地图注记图层
    const tiandituAnnotationLayer = new modules.WebTileLayer({
      urlTemplate: "http://t{subDomain}.tianditu.gov.cn/DataServer?T=cva_w&x={col}&y={row}&l={level}&tk=" + (import.meta.env.VITE_TDT_KEY || ''),
      subDomains: ["0", "1", "2", "3", "4", "5", "6", "7"],
      title: "Tianditu Annotation"
    });

  for (const layer of [tiandituLayer, tiandituAnnotationLayer]) {
    layer.urlTemplate = layer.urlTemplate.replace(/^http:/, 'https:');
  }
  return new modules.Basemap({
    title: '天地图', baseLayers: [tiandituLayer], referenceLayers: [tiandituAnnotationLayer]
  });
}

async function loadBasemap() {
  if (!mounted || !instances.map || basemapRequest) return;
  const map = instances.map;
  basemapStatus.value = 'loading';

  // Check a tile at the initial view, even if the map service metadata is available.
  const [longitude, latitude] = MAP_CONFIG.center;
  const level = MAP_CONFIG.zoom;
  const columns = 2 ** level;
  const col = Math.floor((longitude + 180) / 360 * columns);
  const y = Math.asinh(Math.tan(latitude * Math.PI / 180));
  const row = Math.floor((1 - y / Math.PI) / 2 * columns);

  for (const createBasemap of [createImageryBasemap, createTiandituBasemap]) {
    const candidate = createBasemap();
    const request = new AbortController();
    basemapRequest = request;
    const timeout = setTimeout(() => request.abort(), 7000);
    try {
      const layer = candidate.baseLayers.getItemAt(0);
      await layer.load({ signal: request.signal });
      await layer.fetchTile(level, row, col, { signal: request.signal });
      if (!mounted) return;
      map.basemap = candidate;
      basemapStatus.value = 'ready';
      return;
    } catch {
      if (!mounted) return;
    } finally {
      clearTimeout(timeout);
      basemapRequest = null;
      if (map.basemap !== candidate) candidate.destroy();
    }
  }

  basemapStatus.value = 'error';
}

// 加载建筑巡检区
// 加载建筑巡检区
const loadDangerArea = async () => {
  try {
    dangerAreaStore.loadFromLocalStorage()
    dangerArea = dangerAreaStore.dangerAreas

    if (isMapReady.value && instances.mapView) {
      dangerArea.forEach(area => {
        // 验证path是否为有效的坐标数组
        if (Array.isArray(area.path) && area.path.length > 0) {
          const polygon = {
            type: 'polygon',
            rings: [area.path.map(([lon, lat]) => gcj02towgs84(lon, lat))],
            spatialReference: { wkid: 4326 }
          };

          const simpleFillSymbol = {
            type: "simple-fill",
            color: [255, 255, 0, 0.5], // 荧光黄色填充，提高不透明度
            outline: { color: [255, 165, 0], width: 3 }, // 橙色轮廓，增加宽度
          };

          const graphic = new modules.Graphic({
            geometry: polygon,
            symbol: simpleFillSymbol,
          });
          console.log('添加图形:', polygon);
          instances.graphicsLayer.add(graphic);
          // 直接刷新视图，移除错误的stationary.then调用
          //instances.mapView.refresh();
        }
      });

      ElMessage.success(`成功加载 ${dangerArea.length} 个建筑巡检区`);
      // 验证图层中的图形数量
      console.log('图层中的图形数量:', instances.graphicsLayer.graphics.length);
    }
  } catch (error) {
    console.error('加载建筑巡检区失败:', error);
    ElMessage.error(`加载建筑巡检区失败: ${error.message}`);
  }
};

// 初始化地图
const initMap = async () => {
  try {
    isLoading.value = true;
    isMapReady.value = false;

    const loadedModules = await loadModules([
      'esri/widgets/Sketch',
      'esri/Map', // 替换 WebMap 为 Map
      'esri/layers/GraphicsLayer',
      'esri/layers/WebTileLayer',
      'esri/layers/TileLayer',
      'esri/layers/support/TileInfo',
      'esri/Basemap',
      'esri/views/MapView',
      'esri/widgets/ScaleBar',
      'esri/geometry/Polygon',
      'esri/Graphic',
      'esri/geometry/support/geodesicUtils',
      'esri/geometry/projection',// 预加载投影模块,
      'esri/geometry/support/webMercatorUtils',
      'esri/layers/WMSLayer'
    ]);
    if (!mounted) return;

    const moduleKeys = [
      'Sketch', 'Map', 'GraphicsLayer', 'WebTileLayer', 'TileLayer', 'TileInfo', 'Basemap',
      'MapView', 'ScaleBar',
      'Polygon', 'Graphic', 'geodesicUtils',
      'projection',// 添加投影模块引用
      'webMercatorUtils',
      'WMSLayer'
    ];
    moduleKeys.forEach((key, index) => {
      modules[key] = loadedModules[index];
    });

    // 创建图形图层
    instances.graphicsLayer = new modules.GraphicsLayer({
      title: "用户绘制图形"
    });

    wmsLayer = new modules.WMSLayer({
      url: "http://127.0.0.1:8070/geoserver/Cloud/wms",
      sublayers: [{
        name: "Cloud:kongzhidian5_transparent_mosaic_group1"
      }],
      title: "Kongzhidian5 WMS Layer",
      visible: isImageryLayerVisible.value,
      spatialReference: { wkid: 4548 } // 注意：ArcGIS 对 EPSG:4548 支持需确认
    });

    instances.map = new modules.Map({
      layers: props.inspection ? [instances.graphicsLayer] : [instances.graphicsLayer, wmsLayer]
    });

    // 创建地图视图
    instances.mapView = new modules.MapView({
      map: instances.map,
      container: mapContainer.value,
      center: MAP_CONFIG.center,
      zoom: MAP_CONFIG.zoom,
      spatialReference: { wkid: 3857 },
      constraints: { lods: modules.TileInfo.create().lods },
      heading: 0,
    });

    // 添加地图控件
    instances.mapView.ui.add(new modules.ScaleBar({ view: instances.mapView }), "bottom-left");

    // 初始化Sketch组件
    initSketchWidget();

    // 等待地图就绪
    await instances.mapView.when();
    if (!mounted) return;

    // 初始化图形计数
    updateGraphicCount();

    // 监听图形数量变化
    instances.graphicsLayer.on('change', updateGraphicCount);

    // 定时检查图形数量
    graphicCountTimer = setInterval(updateGraphicCount, 500);

    isMapReady.value = true;
    isLoading.value = false;
    loadBasemap();
    if (props.inspection) {
      survey = createInspectionSketch(modules, instances, lineStore)
      if (!sketch.value) survey.clear()
      else {
        inspectionGraphic.value = survey.restore()
        updateGraphicCount()
        const bounds = inspectionGraphic.value.geometry.extent
        if (bounds.width > 1 && bounds.height > 1) instances.mapView.goTo(bounds.expand(1.6), {animate:false}).catch(() => {})
        else instances.mapView.goTo(inspectionGraphic.value, {animate:false}).catch(() => {})
      }
    }
  } catch (error) {
    if (!mounted) return;
    handleError('地图初始化失败', error);
    isLoading.value = false;
    isMapReady.value = false;
  }
};

// 添加切换影像图层可见性的方法
const toggleImageryLayer = () => {
  // if (!instances.imageryLayer) {
  //   console.error('影像图层未初始化');
  //   ElMessage.error('操作失败：影像图层未初始化');
  //   return;
  // }

  // 切换图层可见性
  isImageryLayerVisible.value = !isImageryLayerVisible.value;
  if (props.inspection && !instances.map.layers.includes(wmsLayer)) instances.map.add(wmsLayer)
  wmsLayer.visible = isImageryLayerVisible.value;

  // 显示提示消息
  ElMessage.info(
    isImageryLayerVisible.value ?
      '正射影像图层已显示' :
      '正射影像图层已隐藏'
  );
};

// 初始化Sketch组件
const initSketchWidget = () => {
  // 创建Sketch组件
  instances.sketch = new modules.Sketch({
    layer: instances.graphicsLayer,
    view: instances.mapView,
    container: document.createElement('div'), // 隐藏默认UI
    availableCreateTools: ['point', 'polyline', 'polygon'],
    creationMode: props.inspection ? "single" : "update",
    updateOptions: {
      enableRotation: true,
      enableScaling: true,
      enableMoving: true
    }
  });

  // 保存视图模型引用
  instances.sketchViewModel = instances.sketch.viewModel;

  // 监听Sketch事件
  instances.sketch.on('create', async (event) => {
    // 更新操作状态
    if (props.inspection && event.state === 'cancel') activeTool.value = ''
    if (event.state === 'start') {
      isOperationActive.value = true;
    } else if (event.state === 'complete' || event.state === 'cancel') {
      isOperationActive.value = false;
      if (event.state === 'complete') {
        const geomType = event.graphic.geometry.type;
        if (props.inspection) {
          activeTool.value = ''
          if (geomType !== 'point') return updateInspection(event.graphic)
          updateGraphicCount()
          return
        }
        if (geomType === 'polygon' || geomType === 'polyline') inspectionGraphic.value = event.graphic
        ElMessage.success(`已创建${getGraphicTypeName(geomType)}`);

        // 处理折线长度计算
        if (geomType === 'polyline') {
          // 确保几何图形有正确的空间参考
          let geometry = event.graphic.geometry;

          // 如果没有空间参考，使用地图的空间参考
          if (!geometry.spatialReference) {
            geometry.spatialReference = instances.mapView.spatialReference;
          }

          // 确保使用WGS84 (wkid:4326) 计算测地线长度
          if (geometry.spatialReference.wkid !== 4326) {
            // 确保投影引擎已加载
            if (!modules.projection.isLoaded()) {
              await modules.projection.load();
            }
            // 投影到WGS84
            geometry = modules.projection.project(geometry, { wkid: 4326 });
            console.log('投影后的坐标:', geometry.paths[0]);
            lineStore.pointList = geometry.paths[0];
          }

          // 计算长度
          const lengths = modules.geodesicUtils.geodesicLengths([geometry], 'kilometers');
          lineStore.lineLength = lengths[0]; // 取第一个结果
          console.log('航线长度:', lineStore.lineLength, '公里');
          console.log('航线坐标:', lineStore.pointList);
        } else if (geomType === 'polygon') {
          // 处理多边形类型，打印顶点信息
          let geometry = event.graphic.geometry;

          // 确保几何图形有正确的空间参考
          if (!geometry.spatialReference) {
            geometry.spatialReference = instances.mapView.spatialReference;
          }

          // 确保使用WGS84 (wkid:4326) 显示坐标
          if (geometry.spatialReference.wkid !== 4326) {
            // 确保投影引擎已加载
            if (!modules.projection.isLoaded()) {
              await modules.projection.load();
            }
            // 投影到WGS84
            geometry = modules.projection.project(geometry, { wkid: 4326 });
          }

          // 多边形的顶点信息存储在rings中
          console.log('多边形顶点坐标:', geometry.rings);
          console.log('多边形几何:', geometry.spatialReference.wkid);
          // 清空长度
          lineStore.lineLength = 0;
        } else {
          // 其他类型清空长度
          lineStore.lineLength = 0;
        }

        // 强制更新图形计数
        updateGraphicCount();

        // 延迟重置工具状态
        setTimeout(() => {
          activeTool.value = '';
        }, 0);
      }
    }
  });

  instances.sketch.on('update', (event) => {
    if (event.state === 'start') {
      isOperationActive.value = true;
    } else if (event.state === 'complete' || event.state === 'cancel') {
      isOperationActive.value = false;
      if (event.state === 'complete' && event.graphics.length > 0) {
        const geomType = event.graphics[0].geometry.type;
        if (props.inspection && geomType !== 'point') return updateInspection(event.graphics[0])
        if (geomType === 'polygon' || geomType === 'polyline') inspectionGraphic.value = event.graphics[0]
        ElMessage.success(`${getGraphicTypeName(geomType)}已更新`);

        // 如果是折线，重新计算长度
        if (geomType === 'polyline') {
          // 这里可以添加更新长度的逻辑
        }

        updateGraphicCount();
      }
    }
  });

  instances.sketch.on('delete', event => {
    if (event.graphics.includes(inspectionGraphic.value)) {
      inspectionGraphic.value = null
      survey?.clear()
    }
    updateGraphicCount();
    ElMessage.success('图形已删除');
    isOperationActive.value = false;
    if (!props.inspection) lineStore.lineLength = 0;
  });

  // 监听sketch状态变化
  instances.sketchViewModel.on('state-change', (event) => {
    isOperationActive.value = event.newState === 'active';
  });
};

// 更新图形计数
const updateGraphicCount = () => {
  if (instances.graphicsLayer) {
    const newCount = instances.graphicsLayer.graphics.length;
    if (graphicCount.value !== newCount) {
      graphicCount.value = newCount;
    }
  }
};

// 切换绘制工具
const toggleTool = (toolType) => {
  if (!instances.sketchViewModel) return;

  if (activeTool.value === toolType) {
    instances.sketchViewModel.cancel();
    activeTool.value = '';
    isOperationActive.value = false;
    return;
  }

  if (isEditing.value) {
    toggleEditMode();
  }

  instances.sketchViewModel.create(toolType);
  activeTool.value = toolType;
  if (!props.inspection) ElMessage.info(`开始绘制${getGraphicTypeName(toolType)}`);
};

// 切换编辑模式
const toggleEditMode = () => {
  if (!instances.sketchViewModel) return;
  if (isEditing.value) {
    instances.sketchViewModel.cancel();
    isEditing.value = false;
    isOperationActive.value = false;
    ElMessage.info('已退出编辑模式');
  } else {
    isEditing.value = true;
    ElMessage.info('编辑模式已激活，请单击要编辑的图形');
  }
};

// 清除所有图形
const clearAllGraphics = () => {
  if (!instances.graphicsLayer) {
    console.error('图形图层未初始化');
    ElMessage.error('清除失败：图形图层未初始化');
    return;
  }

  const currentGraphicsCount = instances.graphicsLayer.graphics.length;

  if (currentGraphicsCount === 0) {
    ElMessage.info('没有可清除的图形');
    return;
  }

  try {
    if (instances.sketchViewModel) {
      instances.sketchViewModel.cancel();
    }

    instances.graphicsLayer.removeAll();
    survey?.clear()
    inspectionGraphic.value = null

    // 重置状态
    graphicCount.value = 0;
    activeTool.value = '';
    isEditing.value = false;
    isOperationActive.value = false;
    lineStore.lineLength = 0;

    ElMessage.success('所有图形已清除');
  } catch (error) {
    console.error('清除图形失败:', error);
    ElMessage.error(`清除失败: ${error.message}`);
  }
};

// 获取图形类型名称
const getGraphicTypeName = (type) => {
  const typeMap = {
    'point': '点',
    'polyline': '折线',
    'polygon': '多边形'
  };
  return typeMap[type] || type;
};

// 错误处理
const handleError = (message, error) => {
  console.error(`${message}:`, error);
  ElMessage.error(`${message}: ${error.message || '未知错误'}`);
};


// 展示流数据面板
const panelVisible = ref(false)
const showLivestream = () => {
  panelVisible.value = true
  // 已有流的数据源列表
  const streams = ["http://127.0.0.1:8080/live/" + (import.meta.env.VITE_SN_DOCK2_DEVICE || '') + "-81-0-0.flv", "http://127.0.0.1:8080/live/" + (import.meta.env.VITE_SN_DOCK2_GATEWAY || '') + "-165-0-7.flv",];
  const grid = document.getElementById('streamsGrid');
  grid.innerHTML = ''; // 清空之前的流

  streams.forEach(stream => {
    let div = document.createElement('div');
    div.className = 'stream';
    div.innerHTML = `<video src="${stream}.vlc" autoplay controls></video><div class="close-btn" onclick="shrinkStream(this)">×</div>`;
    div.onclick = function () { expandStream(this); };
    grid.appendChild(div);
  });

  return true;
}

const hidePanel = () => {
  panelVisible.value = false
}

const expandStream = (element) => {
  element.classList.toggle('expanded');
}

const shrinkStream = (element) => {
  element.parentElement.classList.remove('expanded');
}

// 监听编辑状态变化
watch(isEditing, (newVal) => {
  if (newVal && instances.sketchViewModel && activeTool.value) {
    instances.sketchViewModel.cancel();
    activeTool.value = '';
  }
});

// 生命周期钩子
onMounted(() => {
  if (mapContainer.value) {
    initMap();
  } else {
    console.error("地图容器未找到");
    isLoading.value = false;
  }
});

onUnmounted(() => {
  mounted = false;
  basemapRequest?.abort();
  clearInterval(graphicCountTimer);
  if (instances.sketch) {
    instances.sketch.destroy();
  }
  if (instances.mapView) {
    instances.mapView.destroy();
  }
  Object.keys(instances).forEach(key => instances[key] = null);
});
</script>

<style scoped>
.map-container {
  position: relative;
  width: 100%;
  height: 100%;
  padding: 0;
  margin: 0;
  overflow: hidden;
}

.map-view {
  width: 100%;
  height: 100%;
}

.basemap-feedback {
  position: absolute;
  top: 14px;
  left: 50%;
  transform: translateX(-50%);
  z-index: 2;
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: center;
  gap: 8px;
  width: max-content;
  max-width: calc(100% - 76px);
  padding: 8px 10px;
  border: 1px solid var(--command-border);
  border-radius: 6px;
  background: var(--command-panel);
  color: var(--command-text);
  text-align: center;
}

/* 图标按钮样式 */
.draw-controls {
  position: absolute;
  top: 50%;
  /* 垂直居中 */
  right: 20px;
  /* 右侧固定间距 */
  transform: translateY(-50%);
  /* 精确垂直居中 */
  z-index: 1000;
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.control-group {
  background: var(--command-panel-glass);
  border: 1px solid var(--command-border);
  border-radius: 8px;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
  padding: 8px;
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.icon-btn {
  width: 40px;
  height: 40px;
  border-radius: 6px !important;
  display: flex !important;
  align-items: center !important;
  justify-content: center !important;
  padding: 0 !important;
  transition: all 0.2s ease !important;
  margin: 0 auto;
}

.icon-btn:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 8px rgba(0, 0, 0, 0.15) !important;
}

.icon-btn.danger {
  background-color: #ff4d4f !important;
  border-color: #ff4d4f !important;
}

.icon-btn.danger:hover {
  background-color: #f5222d !important;
  border-color: #f5222d !important;
}

/* 加载状态 */
.loading-overlay {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background-color: var(--command-panel-glass);
  display: flex;
  justify-content: center;
  align-items: center;
  z-index: 999;
  backdrop-filter: blur(2px);
}

.loading-spinner {
  text-align: center;
}

.loading-spinner p {
  margin-top: 16px;
  color: var(--command-text);
  font-size: 16px;
  font-weight: 500;
  margin-bottom: 0;
}

/* 编辑提示 */
.edit-tips {
  position: absolute;
  bottom: 50px;
  left: 5px;
  z-index: 1000;
  background-color: var(--command-panel-glass);
  border: 1px solid var(--command-border);
  border-radius: 8px;
  padding: 12px 16px;
  font-size: 13px;
  color: var(--command-text);
  max-width: 320px;
  box-shadow: 0 4px 16px rgba(0, 0, 0, 0.12);
  backdrop-filter: blur(4px);
}

.tips-header {
  display: flex;
  align-items: center;
  margin-bottom: 8px;
}

.tips-header h4 {
  margin: 0 0 0 8px;
  font-size: 15px;
  color: var(--command-accent);
}

.tips-icon {
  font-size: 18px;
}

.tips-list {
  margin: 0;
  padding-left: 20px;
  line-height: 1.6;
}

.tips-list li {
  margin-bottom: 4px;
}

/* 信息卡片 */
.info-card {
  position: absolute;
  bottom: 40px;
  right: 20px;
  z-index: 1000;
  background-color: var(--command-panel-glass);
  border: 1px solid var(--command-border);
  border-radius: 8px;
  padding: 10px 14px;
  box-shadow: 0 4px 16px rgba(0, 0, 0, 0.12);
  backdrop-filter: blur(4px);
  min-width: 180px;
}

.info-item {
  margin-bottom: 6px;
  font-size: 13px;
}

.info-item:last-child {
  margin-bottom: 0;
}

.info-label {
  color: var(--command-muted);
  display: inline-block;
  width: 70px;
}

.info-value {
  color: var(--command-accent);
  font-weight: 500;
}

/* 响应式调整 */
@media (max-width: 768px) {
  .draw-controls {
    top: auto;
    bottom: 20px;
    right: 20px;
    transform: none;
    flex-direction: row;
  }

  .control-group {
    flex-direction: row;
  }

  .icon-btn {
    width: 36px;
    height: 36px;
  }

  .edit-tips,
  .info-card {
    max-width: calc(100% - 40px);
    font-size: 12px;
  }

  .info-card {
    bottom: 90px;
  }
}

.map-instruction {
  position:absolute; bottom:32px; left:50%; transform:translateX(-50%);
  background:var(--command-panel-glass); border:1px solid var(--command-border);
  color:var(--command-text); font-size:13px; line-height:1.4; padding:8px 13px;
  border-radius:6px; white-space:nowrap; pointer-events:none;
}
.planning .control-group { padding:4px; gap:2px; }
.planning .icon-btn {
  width:34px; height:34px; font-size:17px;
  background:transparent; color:var(--command-text); border-color:transparent;
}
.planning .icon-btn:hover { background:var(--command-accent-soft); color:var(--command-accent); transform:none; }
.planning .icon-btn.danger { background:transparent !important; color:var(--command-danger); border-color:transparent !important; }
.planning .icon-btn.is-disabled { opacity:.48 }
@media (max-width:780px), (max-height:540px) {
  .planning .draw-controls { top:10px; right:8px; bottom:auto; transform:none; flex-direction:row; gap:4px; }
  .planning .control-group { flex-direction:row; padding:2px; gap:0; }
  .planning .icon-btn { width:clamp(26px,8vw,34px); height:32px; }
  .planning .basemap-feedback { top:55px; }
  .map-instruction { bottom:44px; font-size:12px; }
}
/* 流展示面板 */
.stream-panel {
  position: fixed;
  /* ← 关键：脱离文档流 */
  top: 20px;
  right: 20px;
  width: 640px;
  height: 640px;
  background: var(--command-panel);
  border: 1px solid var(--command-border);
  box-shadow: 0 10px 24px #17131c99;
  z-index: 99999;
  /* ← 足够高，盖住所有元素 */
  padding: 12px;
  box-sizing: border-box;
}

.close-btn {
  position: absolute;
  top: 10px;
  right: 10px;
  font-size: 20px;
  cursor: pointer;
}

.stream {
  width: 25%;
  padding-top: 25%;
  /* 保持正方形 */
  float: left;
  position: relative;
  background: #444;
}

.stream video {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
}

.stream.expanded {
  width: 50% !important;
  padding-top: 50% !important;
}
</style>
