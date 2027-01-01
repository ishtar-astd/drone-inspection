<template>
  <div class="command-view mission-page">
    <header class="command-page-heading">
      <ThemeDrawing/>
      <div>
        <h1>绘制建筑巡检区</h1>
        <p>在地图上划定巡检范围，定位航拍识别线索。</p>
      </div>
      <div class="command-actions">
        <RouterLink to="/planeRoute/editLine" class="planner-link">二维航线规划</RouterLink>
        <el-button :icon="Document" @click="openLedger">查看巡检台账</el-button>
      </div>
    </header>

    <div class="inspection-workspace">
      <section class="command-panel map-panel" aria-label="巡检地图">
        <div class="map-toolbar">
          <div class="command-actions">
            <h2>巡检地图</h2>
            <input id="tipinput" v-model="inputValue" class="command-field address-search" type="search"
              aria-label="搜索地址" placeholder="搜索地址" :disabled="!mapLoaded">
            <el-button size="small" :icon="Files" :aria-pressed="dangerAreaStore.isDangerAreasVisible"
              :disabled="!mapLoaded || isDrawing || isEditing" @click="toggleAreas">巡检图层</el-button>
            <el-button v-if="!isDrawing" size="small" type="primary" :icon="MapLocation"
              :disabled="!mapLoaded || isEditing" @click="startDrawing">开始绘制</el-button>
            <template v-else>
              <el-button size="small" @click="cancelDrawing">取消</el-button>
              <el-button size="small" type="primary" :disabled="points.length < 3" @click="finishDrawing">结束绘制</el-button>
            </template>
          </div>
          <p v-if="isDrawing" class="map-instruction" role="status">点击地图添加顶点 · 已添加 {{ points.length }} 个</p>
          <p v-else-if="isEditing" class="map-instruction">拖动边界顶点，完成后点击「保存编辑」。</p>
        </div>

        <div class="map-surface">
          <div ref="mapContainer" class="map-canvas"></div>
          <p v-if="!mapLoaded" class="map-state" role="status">{{ mapError || '正在加载高德地图…' }}</p>
          <div v-else class="map-legend" aria-label="地图图例">
            <span><i class="legend-area"></i>巡检区</span>
            <span><i class="legend-finding"></i>识别线索</span>
          </div>
        </div>
      </section>

      <aside class="command-panel inspection-queue" aria-label="巡检区操作和识别线索">
        <section class="area-actions">
          <div class="command-panel-heading">
            <h2>巡检区操作</h2>
            <span class="area-selection">{{ selectedDangerArea ? '已选中巡检区' : '未选中巡检区' }}</span>
          </div>
          <div class="command-actions">
            <el-button size="small" :icon="Edit" :disabled="!canEditOrDelete || isDrawing" @click="editPolygon">
              {{ isEditing ? '保存编辑' : '编辑巡检区' }}
            </el-button>
            <el-button size="small" type="danger" plain :icon="Delete"
              :disabled="!canEditOrDelete || isEditing || isDrawing" @click="deleteSelectedDangerArea">删除</el-button>
          </div>
        </section>

        <section class="finding-section">
          <div class="command-panel-heading">
            <h2>识别线索</h2>
            <select v-model="reviewFilter" class="command-field" aria-label="筛选线索状态">
              <option value="">全部状态</option>
              <option v-for="status in reviewStates" :key="status" :value="status">{{ status }}</option>
            </select>
          </div>
          <ul v-if="visibleFindings.length" class="finding-list">
            <li v-for="item in visibleFindings" :key="item.id">
              <button type="button" class="finding-card" :aria-pressed="route.query.building === item.id"
                :disabled="!mapLoaded || isDrawing || isEditing" @click="locateFinding(item)">
                <el-icon class="finding-icon"><Location /></el-icon>
                <span class="finding-text"><strong>{{ item.category }}</strong><small>{{ item.location || '位置未登记' }}</small></span>
                <span class="command-status" :data-status="item.status">{{ item.status }}</span>
              </button>
            </li>
          </ul>
          <div v-else class="queue-empty">
            <el-icon><Location /></el-icon>
            <p>{{ inspection.findings.length ? '当前状态下无线索' : '暂无建筑识别线索' }}</p>
            <el-button v-if="!inspection.findings.length" size="small" @click="openLedger">前往台账导入成果</el-button>
          </div>
          <div v-if="selectedFinding" class="finding-detail">
            <span>置信度 <strong>{{ selectedFinding.confidence === null ? '—' : Math.round(selectedFinding.confidence * 100) + '%' }}</strong></span>
            <span>轮廓面积 <strong>{{ selectedFindingArea === null ? '—' : selectedFindingArea.toFixed(1) + ' m²' }}</strong></span>
          </div>
        </section>
      </aside>
    </div>

    <BuildingInspectionStats :area-count="dangerAreaStore.dangerAreas.length" />
  </div>
</template>

<script setup>
import { currentTheme } from '@/styles/theme'
import ThemeDrawing from '@/components/ThemeDrawing.vue'
import AMapLoader from '@amap/amap-jsapi-loader';
import { onMounted, onBeforeUnmount, ref, watch, computed } from 'vue';
import { ElMessage } from 'element-plus';
import { Delete, Document, Edit, Files, Location, MapLocation } from '@element-plus/icons-vue';
import { useRoute, useRouter } from 'vue-router';
import BuildingInspectionStats from '@/components/BuildingInspectionStats.vue';
import { useDangerAreaStore } from '@/store/editOrOnduty/dangerArea';
import { useBuildingInspection, findingArea, findingCoordinate, reviewStates } from '@/store/buildingInspection';
import { wgs84togcj02 } from '@/vendors/coordtransform';

const map = ref(null);
const mapContainer = ref(null);
const inputValue = ref('');
const mapError = ref('');
const currentDrawnPolygon = ref(null);
const tempPolygon = ref(null);
const isEditing = ref(false); 
const polyEditor = ref(null); 
const mapLoaded = ref(false);
const isDrawing = ref(false);
const points = ref([]);
const dangerAreaStore = useDangerAreaStore();
const allDangerAreaPolygons = ref([]);
const selectedDangerArea = ref(null);
const inspection = useBuildingInspection();
const route = useRoute();
const router = useRouter();
const reviewFilter = ref('');
const visibleFindings = computed(() => inspection.findings.filter(item => !reviewFilter.value || item.status === reviewFilter.value));
const selectedFinding = computed(() => inspection.findings.find(item => item.id === route.query.building));
const selectedFindingArea = computed(() => selectedFinding.value ? findingArea(selectedFinding.value) : null);
let buildingOverlays = [];
let active = true;

const areaStyle = { strokeWeight: 2, strokeOpacity: .95, fillOpacity: .18 };
let findingColor;
const openLedger = () => router.push({ name: 'Data_analysis', query: { inspection: 'building' } });

function locateFinding(item) {
  if (!mapLoaded.value || isDrawing.value || isEditing.value) return;
  if (route.query.building === item.id) {
    const [lon, lat] = findingCoordinate(item);
    map.value.setZoomAndCenter(18, wgs84togcj02(lon, lat));
  } else {
    router.replace({ name: 'DangerArea', query: { ...route.query, building: item.id } });
  }
}

function renderBuildingFindings() {
  if (!mapLoaded.value) return;
  if (buildingOverlays.length) map.value.remove(buildingOverlays);
  buildingOverlays = inspection.findings.filter(item => item.status !== '已排除' || item.id === route.query.building).map(item => {
    const selected = item.id === route.query.building;
    const [lon, lat] = findingCoordinate(item);
    const position = wgs84togcj02(lon, lat);
    if (selected) map.value.setZoomAndCenter(18, position);
    const overlay = item.geometry.type === 'Point' ? new AMap.Marker({
      position, title: item.category, anchor: 'center',
      content: selected ? '<span class="inspection-point is-selected"></span>' : '<span class="inspection-point"></span>'
    }) : new AMap.Polygon({
      path: item.geometry.coordinates.map(ring => ring.map(([x, y]) => wgs84togcj02(x, y))),
      strokeColor: findingColor, strokeWeight: selected ? 4 : 2, fillColor: findingColor, fillOpacity: .35, zIndex: 1100
    });
    overlay.on('click', () => locateFinding(item));
    return overlay;
  });
  if (buildingOverlays.length) map.value.add(buildingOverlays);
}
watch([() => route.query.building, () => inspection.findings], renderBuildingFindings);

// 计算属性：判断是否可以编辑或删除
const canEditOrDelete = computed(() => {
  return mapLoaded.value && selectedDangerArea.value !== null;
});

// 提取创建多边形的函数
const createPolygon = (path, options) => {
  return new AMap.Polygon({
    path,
    strokeStyle: "solid",
    ...options
  });
};

// 监听本地存储变化，更新多边形显示
const setupDangerAreaWatch = () => {
  watch([() => dangerAreaStore.dangerAreas, mapLoaded], ([newAreas]) => {
    if (!mapLoaded.value || isEditing.value) return;
    const selectedId = selectedDangerArea.value?.id;
    allDangerAreaPolygons.value.forEach(({ polygon }) => {
      polygon.off('click');
      polygon.setMap(null);
    });
    
    allDangerAreaPolygons.value = newAreas.map((area) => {
      const polygon = createPolygon(area.path, {
        ...areaStyle,
        zIndex: 950,
        map: dangerAreaStore.isDangerAreasVisible ? map.value : null
      });
      
      setupPolygonClickEvent({ id: area.id, polygon });
      
      return { id: area.id, polygon };
    });
    selectedDangerArea.value = allDangerAreaPolygons.value.find(area => area.id === selectedId) ?? null;
  }, { deep: true, immediate: true });
};

// 提取设置多边形点击事件的函数
const setupPolygonClickEvent = (polygonInfo) => {
  polygonInfo.polygon.on('click', () => {
    if (isDrawing.value || isEditing.value) return;
    selectedDangerArea.value = polygonInfo;
    ElMessage({ message: '已选中建筑巡检区', type: 'info' });
  });
};

watch(selectedDangerArea, (current, previous) => {
  previous?.polygon.setOptions(areaStyle);
  current?.polygon.setOptions({ ...areaStyle, strokeWeight: 4, fillOpacity: .3 });
});

// 生成唯一 ID
const generateUniqueId = () => {
  return `${Date.now()}-${Math.random().toString(36).slice(2)}`;
};

// 开始打点函数
const startDrawing = () => {
  if (mapLoaded.value) {
    if (!dangerAreaStore.isDangerAreasVisible) showAllDangerAreas();
    isDrawing.value = true;
    points.value = [];
    selectedDangerArea.value = null;
    cleanupTempPolygon();
    
    ElMessage({
      message: '开始打点，请在地图上点击确定多边形顶点',
      type: 'info',
    });
    
    map.value.on('mousemove', handleMouseMove);
    map.value.on('click', handleMapClick);
    map.value.on('dblclick', finishDrawing);
  }
};

const cancelDrawing = () => {
  isDrawing.value = false;
  points.value = [];
  removeMapListeners();
  cleanupTempPolygon();
};

// 处理地图点击事件
const handleMapClick = (e) => {
  if (isDrawing.value) {
    const point = [e.lnglat.lng, e.lnglat.lat];
    points.value.push(point);
  }
};

// 处理鼠标移动事件
const handleMouseMove = (e) => {
  if (isDrawing.value && points.value.length > 0) {
    const tempPoints = [...points.value];
    const mousePoint = [e.lnglat.lng, e.lnglat.lat];
    tempPoints.push(mousePoint);
    if (tempPoints.length >= 3) {
      if (tempPolygon.value) {
        tempPolygon.value.setPath(tempPoints);
      } else {
        tempPolygon.value = createPolygon(tempPoints, {
          ...areaStyle,
          strokeStyle: 'dashed',
          zIndex: 900,
        });
        map.value.add(tempPolygon.value);
      }
    }
  }
};

// 结束打点函数
const finishDrawing = () => {
  if (mapLoaded.value && isDrawing.value && points.value.length >= 3) {
    isDrawing.value = false;
    removeMapListeners();
    cleanupTempPolygon();
    
    currentDrawnPolygon.value = createPolygon(points.value, {
      ...areaStyle,
      zIndex: 1000,
    });
    map.value.add(currentDrawnPolygon.value);
    
    const areaId = generateUniqueId();
    dangerAreaStore.addDangerArea({
      id: areaId,
      path: points.value
    });
    
    const newPolygon = { id: areaId, polygon: currentDrawnPolygon.value };
    allDangerAreaPolygons.value.push(newPolygon);
    
    setupPolygonClickEvent(newPolygon);
    
    selectedDangerArea.value = newPolygon;
    ElMessage({ message: '已选中当前绘制的建筑巡检区', type: 'info' });
    ElMessage({
      message: '建筑巡检区绘制完成',
      type: 'success',
    });
  }
};

// 编辑多边形函数
const editPolygon = () => {
  const targetPolygon = selectedDangerArea.value?.polygon;
  
  if (!targetPolygon) {
    ElMessage({ message: '请先选中要编辑的建筑巡检区', type: 'warning' });
    return;
  }

  if (!isEditing.value) {
    polyEditor.value = new AMap.PolyEditor(map.value, targetPolygon);
    polyEditor.value.open();
    isEditing.value = true;

    polyEditor.value.on('adjust', handlePolygonAdjust);
    polyEditor.value.on('addnode', handleNodeAdd);
    polyEditor.value.on('removenode', handleNodeRemove);

    restrictMapInteraction();
    
    ElMessage({ message: '编辑模式已开启', type: 'info' });
  } else {
    polyEditor.value.off('adjust', handlePolygonAdjust);
    polyEditor.value.off('addnode', handleNodeAdd);
    polyEditor.value.off('removenode', handleNodeRemove);
    polyEditor.value.close();
    isEditing.value = false;
    
    restoreMapInteraction();
    
    const newPath = polyEditor.value.getTarget().getPath().map(point => [point.lng, point.lat]);
    if (selectedDangerArea.value) {
      dangerAreaStore.updateDangerArea({
        id: selectedDangerArea.value.id,
        path: newPath
      });
    }
    ElMessage({ message: '编辑模式已关闭，建筑巡检区已更新', type: 'info' });
  }
};

// 处理多边形调整事件
const handlePolygonAdjust = () => {
  const newPath = polyEditor.value.getTarget().getPath().map(point => [point.lng, point.lat]);
  if (selectedDangerArea.value) {
    dangerAreaStore.updateDangerArea({
      id: selectedDangerArea.value.id,
      path: newPath
    });
  }
};

// 处理节点添加事件
const handleNodeAdd = () => {
  const newPath = polyEditor.value.getTarget().getPath().map(point => [point.lng, point.lat]);
  if (selectedDangerArea.value) {
    dangerAreaStore.updateDangerArea({
      id: selectedDangerArea.value.id,
      path: newPath
    });
  }
};

// 处理节点删除事件
const handleNodeRemove = () => {
  const newPath = polyEditor.value.getTarget().getPath().map(point => [point.lng, point.lat]);
  if (selectedDangerArea.value) {
    dangerAreaStore.updateDangerArea({
      id: selectedDangerArea.value.id,
      path: newPath
    });
  }
};

// 删除选中的建筑巡检区
const deleteSelectedDangerArea = () => {
  if (selectedDangerArea.value) {
    const { id, polygon } = selectedDangerArea.value;
    polygon.setMap(null);
    
    const areaIndex = allDangerAreaPolygons.value.findIndex(area => area.id === id);
    if (areaIndex !== -1) {
      allDangerAreaPolygons.value.splice(areaIndex, 1);
    }
    dangerAreaStore.deleteDangerArea(id);
    
    selectedDangerArea.value = null;
    
    ElMessage({ message: '选中的建筑巡检区已删除', type: 'success' });
  } else {
    ElMessage({ message: '请先选中要删除的建筑巡检区', type: 'warning' });
  }
};

// 显示所有建筑巡检区
const showAllDangerAreas = () => {
  dangerAreaStore.showAllDangerAreas();
  allDangerAreaPolygons.value.forEach(({ polygon }) => {
    polygon.setMap(map.value);
  });
};

// 隐藏所有建筑巡检区
const hideAllDangerAreas = () => {
  dangerAreaStore.hideAllDangerAreas();
  allDangerAreaPolygons.value.forEach(({ polygon }) => {
    polygon.setMap(null);
  });
  selectedDangerArea.value = null;
};

const toggleAreas = () => dangerAreaStore.isDangerAreasVisible ? hideAllDangerAreas() : showAllDangerAreas();

// 提取清除临时多边形的函数
const cleanupTempPolygon = () => {
  if (tempPolygon.value) {
    tempPolygon.value.setMap(null);
    tempPolygon.value = null;
  }
};

// 提取移除地图事件监听的函数
const removeMapListeners = () => {
  map.value.off('mousemove', handleMouseMove);
  map.value.off('click', handleMapClick);
  map.value.off('dblclick', finishDrawing);
};

// 提取限制地图交互的函数
const restrictMapInteraction = () => {
  map.value.setStatus({
    rotateEnable: false,
    pitchEnable: false,
    dragEnable: false
  });
};

// 提取恢复地图交互的函数
const restoreMapInteraction = () => {
  map.value.setStatus({
    rotateEnable: true,
    pitchEnable: true,
    dragEnable: true
  });
};

// 调用封装的 watch 函数
setupDangerAreaWatch();

const mapStyle = computed(() => ({
  chart: 'amap://styles/darkblue', classic: 'amap://styles/dark',
  sky: 'amap://styles/normal', rhine: 'amap://styles/whitesmoke',
})[currentTheme.value.key])

function readMapColors() {
  const theme = getComputedStyle(mapContainer.value);
  areaStyle.strokeColor = areaStyle.fillColor = theme.getPropertyValue('--command-accent').trim();
  findingColor = theme.getPropertyValue('--command-map-finding').trim();
}
watch(mapStyle, style => {
  if (!mapLoaded.value) return
  map.value.setMapStyle(style)
  readMapColors()
  allDangerAreaPolygons.value.forEach(({ polygon }) => polygon.setOptions({
    strokeColor: areaStyle.strokeColor, fillColor: areaStyle.fillColor,
  }))
  renderBuildingFindings()
})
onMounted(() => {
  readMapColors()
  dangerAreaStore.loadFromLocalStorage();
  window._AMapSecurityConfig = {
    securityJsCode: (import.meta.env.VITE_AMAP_SECURITY_CODE || ''),
  };
  
  AMapLoader.load({
    key: (import.meta.env.VITE_AMAP_KEY_3 || ''),
    version: "2.0",
    plugins: [
      'AMap.ToolBar', 'AMap.HawkEye', 'AMap.MapType', 'AMap.Scale', 
      'AMap.ControlBar', 'AMap.Geolocation',
      'AMap.PlaceSearch', 'AMap.AutoComplete', 'AMap.PolyEditor'
    ],
  })
    .then((AMap) => {
      if (!active) return;
      map.value = new AMap.Map(mapContainer.value, {
        pitch: 30,
        terrain: true,
        viewMode: "3D",
        rotateEnable: true,
        pitchEnable: true,
        rotation: 0,
        zoom: 16,
        center: [115.826215, 28.715878],
        mapStyle: mapStyle.value
      });
      
      map.value.addControl(new AMap.HawkEye());
      map.value.addControl(new AMap.Scale());
      map.value.addControl(new AMap.Geolocation());
      map.value.addControl(new AMap.MapType());
      map.value.addControl(new AMap.ControlBar({ position: { top: '78px', left: '10px' } }));
      
      const auto = new AMap.AutoComplete({
        input: 'tipinput',
        city: '',
      });
      
      const placeSearch = new AMap.PlaceSearch({
        map: map.value,
        city: ''
      });
      
      auto.on('select', (e) => {
        placeSearch.setCity(e.poi.adcode);
        placeSearch.search(e.poi.name);
      });
      
      mapLoaded.value = true;
      renderBuildingFindings();
    })
    .catch((e) => {
      if (!active) return;
      mapError.value = '地图加载失败，请刷新页面重试。';
      console.error("地图加载失败:", e);
      ElMessage.error('地图加载失败，请刷新页面');
    });
});
onBeforeUnmount(() => {
  active = false;
  mapLoaded.value = false;
  map.value?.destroy();
});
</script>

<style scoped>
.planner-link { font-size: 14px; color: var(--command-accent); white-space: nowrap; }
.planner-link:hover { text-decoration: underline; }

.inspection-workspace {
  display: grid;
  grid-template-columns: minmax(0, 1fr) minmax(270px, 306px);
  gap: 10px;
  flex: 1;
  min-height: 410px;
}

.map-panel { position: relative; display: flex; flex-direction: column; }
.map-surface {
  position: relative;
  flex: 1;
  min-height: 408px;
  overflow: hidden;
  isolation: isolate;
  border-radius: inherit;
  background-color: var(--command-raised);
  background-image: linear-gradient(var(--command-panel) 1px, transparent 1px), linear-gradient(90deg, var(--command-panel) 1px, transparent 1px);
  background-size: 32px 32px;
}
.map-canvas { position: absolute; inset: 0; }
.map-canvas :deep(.amap-maptype),.map-canvas :deep(.amap-ctrl-list-layer) {
  color:var(--command-text) !important;
  background:var(--command-panel-glass) !important;
  border-radius:var(--command-radius);
}
.map-canvas :deep(.amap-maptype label),.map-canvas :deep(.amap-maptype span) { color:var(--command-text) !important; }
.map-canvas :deep(.amap-maptype input) { accent-color:var(--command-accent); }
.map-canvas :deep(.amap-ctrl-overlay-layer) { border-color:var(--command-border); }
.map-canvas :deep(.amap-ctrl-base-layer),.map-canvas :deep(.amap-ctrl-overlay-layer) {
  background:var(--command-panel) !important;
}
.map-state { position: absolute; inset: 0; display: grid; place-items: center; padding: 20px; color: var(--command-muted); text-align: center; pointer-events: none; }

.map-toolbar {
  position: absolute;
  top: 11px;
  left: 11px;
  z-index: 2;
  max-width: calc(100% - 75px);
  padding: 7px 9px;
  border: 1px solid var(--command-border);
  border-radius: 7px;
  background: var(--command-panel);
  box-shadow: 0 5px 18px #17131c65;
}
.map-toolbar h2 { padding-right: 3px; font-size: 15px; font-weight: 700; }
.address-search { width: clamp(110px, 16vw, 214px); }
.map-toolbar :deep(.el-button[aria-pressed="true"]) { color: var(--command-accent); background: var(--command-accent-soft); }
.map-instruction { padding: 6px 0 0; color: var(--command-accent); font-size: 13px; }

.map-legend {
  position: absolute;
  bottom: 25px;
  left: 12px;
  z-index: 1;
  display: flex;
  gap: 12px;
  padding: 6px 9px;
  border: 1px solid var(--command-border);
  border-radius: 6px;
  background: var(--command-panel);
  font-size: 12px;
  pointer-events: none;
}
.map-legend span { display: inline-flex; align-items: center; gap: 5px; }
.legend-area { width: 12px; height: 10px; border: 1px solid var(--command-accent); background: var(--command-accent-soft); }
.legend-finding { width: 8px; height: 8px; border-radius: 50%; background: var(--command-map-finding); }
.map-canvas :deep(.inspection-point) { display: block; width: 13px; height: 13px; border: 2px solid var(--command-panel); border-radius: 50%; background: var(--command-map-finding); box-shadow: 0 0 0 1px var(--command-map-finding); }
.map-canvas :deep(.inspection-point.is-selected) { width: 18px; height: 18px; border-color: var(--command-text); box-shadow: 0 0 0 4px color-mix(in srgb, var(--command-map-finding) 33%, transparent); }

.inspection-queue { display: flex; flex-direction: column; min-height: 0; }
.area-actions { border-bottom: 1px solid var(--command-border); }
.area-actions .command-panel-heading { border: 0; padding-bottom: 8px; }
.area-actions .command-actions { padding: 0 15px 13px; }
.area-selection { color: var(--command-muted); font-size: 12px; }
.finding-section { display: flex; flex-direction: column; flex: 1; min-height: 0; }
.finding-list { display: grid; align-content: start; gap: 7px; max-height: min(38vh, 402px); padding: 10px; overflow-y: auto; }
.finding-card {
  display: grid;
  grid-template-columns: 30px minmax(0, 1fr) auto;
  align-items: center;
  gap: 7px;
  width: 100%;
  padding: 8px;
  border: 1px solid var(--command-border);
  border-radius: 7px;
  background: var(--command-panel);
  color: var(--command-text);
  text-align: left;
  font: inherit;
  cursor: pointer;
}
.finding-card:disabled { cursor: default; }
.finding-card:not(:disabled):hover, .finding-card[aria-pressed="true"] { border-color: var(--command-accent); background: var(--command-accent-soft); }
.finding-icon { width: 30px; height: 30px; border-radius: 6px; color: var(--command-map-finding); background: var(--command-raised); font-size: 16px; }
.finding-text strong, .finding-text small { display: block; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.finding-text small { color: var(--command-muted); font-size: 12px; }
.queue-empty { display: grid; align-content: center; justify-items: center; gap: 10px; flex: 1; min-height: 165px; padding: 16px; color: var(--command-muted); }
.queue-empty .el-icon { color: var(--command-muted); font-size: 23px; }
.finding-detail { display: flex; flex-wrap: wrap; justify-content: space-between; gap: 7px; margin-top: auto; padding: 11px 14px; border-top: 1px solid var(--command-border); color: var(--command-muted); font-size: 12px; }
.finding-detail strong { color: var(--command-text); }

@media (max-width: 850px) {
  .inspection-workspace { grid-template-columns: minmax(0, 1fr); flex: initial; }
  .map-surface { min-height: 400px; }
}

@media (max-width: 560px) {
  .map-toolbar { position: static; max-width: none; border: 0; border-bottom: 1px solid var(--command-border); border-radius: 0; box-shadow: none; }
  .map-surface { min-height: 340px; border-radius: 0 0 var(--command-radius) var(--command-radius); }
}
</style>
