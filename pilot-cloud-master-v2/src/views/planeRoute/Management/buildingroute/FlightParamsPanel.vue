<template>
  <div class="flight-panel" :style="panelStyle" @touchstart.passive="onPointerDown($event)" @mousedown.prevent="onPointerDown($event)">
    <div class="panel-content">
      <div class="header">立面航线</div>

      <div class="stats">
        <div class="stat-item">
          <div class="stat-icon">📏</div>
          <div class="stat-value">{{ polygonArea.toFixed(2) }} m²</div>
        </div>
        <div class="stat-item">
          <div class="stat-icon">📐</div>
          <div class="stat-value">{{ length.toFixed(2) }} km</div>
        </div>
        <div class="stat-item">
          <div class="stat-icon">⏱️</div>
          <div class="stat-value">{{ time.toFixed(2) }} s</div>
        </div>
        <div class="stat-item">
          <div class="stat-icon">📷</div>
          <div class="stat-value">{{ points }}</div>
        </div>
      </div>

      <div class="section">
        <div class="section-content">
          <el-button type="primary" plain @click="$emit('set-reference')">已设置参考起飞点</el-button>
          <el-button type="text" class="reset-btn" @click="$emit('reset-reference')">重设起飞点</el-button>
        </div>
      </div>

      <div class="section">
        <div class="section-title">选择镜头</div>
        <div class="btn-row">
          <el-button :plain="selectedCam!=='vis'" @click="selectCam('vis')" class="cam-btn">可见光</el-button>
          <el-button :plain="selectedCam!=='ir'" @click="selectCam('ir')" class="cam-btn">红外</el-button>
        </div>
      </div>

      <div class="gsd-group section">
        <div class="gsd-row">
          <div class="gsd-label">GSD(可见光)</div>
          <div class="gsd-controls">
            <el-button size="mini" @click="changeGsd(-1)">-1</el-button>
            <el-button size="mini" @click="changeGsd(-0.1)">-0.1</el-button>
            <div class="gsd-value">{{ gsd.toFixed(2) }} cm/pixel</div>
            <el-button size="mini" @click="changeGsd(0.1)">+0.1</el-button>
            <el-button size="mini" @click="changeGsd(1)">+1</el-button>
          </div>
        </div>
        <div class="gsd-row">
          <div class="gsd-label">GSD(红外)</div>
          <div class="gsd-controls">
            <el-button size="mini" @click="changeGsdIr(-1)">-1</el-button>
            <el-button size="mini" @click="changeGsdIr(-0.1)">-0.1</el-button>
            <div class="gsd-value">{{ gsdIr.toFixed(2) }} cm/pixel</div>
            <el-button size="mini" @click="changeGsdIr(0.1)">+0.1</el-button>
            <el-button size="mini" @click="changeGsdIr(1)">+1</el-button>
          </div>
        </div>
      </div>

      <div class="section">
        <div class="section-title">相对被摄面距离</div>
        <div class="distance-container">
          <div class="distance-visual">
            <div class="building-icon">🏢</div>
            <div class="distance-line"></div>
            <div class="camera-icon">📹</div>
            <div class="distance-label">相对测区距离</div>
          </div>
          <div class="distance-controls">
            <el-button size="mini" @click="changeDistance(-10)">-10</el-button>
            <el-button size="mini" @click="changeDistance(-1)">-1</el-button>
            <div class="distance-value">{{ distance }} m</div>
            <el-button size="mini" @click="changeDistance(1)">+1</el-button>
            <el-button size="mini" @click="changeDistance(10)">+10</el-button>
          </div>
        </div>
      </div>

      <div class="section">
        <div class="section-title">安全起飞高度</div>
        <div class="height-controls">
          <el-button size="mini" @click="changetakeOffSecurityHeight(-100)">-100</el-button>
          <el-button size="mini" @click="changetakeOffSecurityHeight(-10)">-10</el-button>
          <div class="height-value">{{ takeOffSecurityHeight }} m</div>
          <el-button size="mini" @click="changetakeOffSecurityHeight(10)">+10</el-button>
          <el-button size="mini" @click="changetakeOffSecurityHeight(100)">+100</el-button>
        </div>
      </div>

      <div class="section">
        <div class="section-title">测区底部高度 (ASL)</div>
        <div class="height-controls">
          <el-button size="mini" @click="changeAreaBottomHeight(-100)">-100</el-button>
          <el-button size="mini" @click="changeAreaBottomHeight(-10)">-10</el-button>
          <div class="height-value">{{ areaBottomHeight }} m</div>
          <el-button size="mini" @click="changeAreaBottomHeight(10)">+10</el-button>
          <el-button size="mini" @click="changeAreaBottomHeight(100)">+100</el-button>
        </div>
      </div>

      <div class="section">
        <div class="section-title">测区顶部高度 (ASL)</div>
        <div class="height-controls">
          <el-button size="mini" @click="changeAreaTopHeight(-100)">-100</el-button>
          <el-button size="mini" @click="changeAreaTopHeight(-10)">-10</el-button>
          <div class="height-value">{{ areaTopHeight }} m</div>
          <el-button size="mini" @click="changeAreaTopHeight(10)">+10</el-button>
          <el-button size="mini" @click="changeAreaTopHeight(100)">+100</el-button>
        </div>
      </div>

      <div class="section">
        <div class="section-title">航线方向</div>
        <el-select v-model="routeDirection" placeholder="选择方向" @change="emitChange('routeDirection', $event)" class="select-control">
          <el-option label="水平方向" value="horizontal" />
          <el-option label="竖直方向" value="vertical" />
        </el-select>
      </div>

      <div class="section">
        <div class="section-title">侧面航线速度</div>
        <div class="speed-row">
          <el-button size="mini" @click="changeFlySpeed(-1)">-1</el-button>
          <el-button size="mini" @click="changeFlySpeed(-0.5)">-0.5</el-button>
          <div class="speed-value">{{ flySpeed.toFixed(1) }} m/s</div>
          <el-button size="mini" @click="changeFlySpeed(0.5)">+0.5</el-button>
          <el-button size="mini" @click="changeFlySpeed(1)">+1</el-button>
        </div>
      </div>

      <div class="section">
        <div class="section-title">航线起始位置</div>
        <el-select v-model="startPos" @change="emitChange('startPos', $event)" class="select-control">
          <el-option label="底部" value="bottom" />
          <el-option label="顶部" value="top" />
        </el-select>
      </div>

      <div class="section">
        <div class="section-title">完成动作</div>
        <el-select v-model="finishAction" @change="emitChange('finishAction', $event)" class="select-control">
          <el-option label="自动返航" value="rth" />
          <el-option label="悬停" value="hover" />
        </el-select>
      </div>

      <el-collapse v-model:active="advancedOpen" class="collapse-panel">
        <el-collapse-item name="1" title="高级设置">
          <div class="adv-field">
            <div class="label">起飞速度</div>
            <div class="small-speed">
              <el-button size="mini" @click="changeTakeoffSpeed(-1)">-</el-button>
              <div class="takeoff-value">{{ takeoffSpeed }} m/s</div>
              <el-button size="mini" @click="changeTakeoffSpeed(1)">+</el-button>
            </div>
          </div>

          <div class="adv-grid">
            <div>
              <div class="label">旁向重叠率</div>
              <div class="small-controls">
                <el-button size="mini" @click="changeLatOverlap(-1)">-1</el-button>
                <div class="percent">{{ lateralOverlap }}%</div>
                <el-button size="mini" @click="changeLatOverlap(1)">+1</el-button>
              </div>
            </div>
            <div>
              <div class="label">航向重叠率</div>
              <div class="small-controls">
                <el-button size="mini" @click="changeLonOverlap(-1)">-1</el-button>
                <div class="percent">{{ forwardOverlap }}%</div>
                <el-button size="mini" @click="changeLonOverlap(1)">+1</el-button>
              </div>
            </div>
            <div>
              <div class="label">航线覆盖率</div>
              <div class="small-controls">
                <el-button size="mini" @click="changeCoverage(-1)">-1</el-button>
                <div class="percent">{{ coverage }}%</div>
                <el-button size="mini" @click="changeCoverage(1)">+1</el-button>
              </div>
            </div>
          </div>

          <div class="adv-field">
            <div class="label">航线覆盖偏转角</div>
            <el-slider v-model="coverAngle" :min="-180" :max="180" @change="emitChange('coverAngle', $event)" />
            <div class="angle-val">{{ coverAngle }}°</div>
          </div>

          <div class="adv-field">
            <div class="label">拍照模式</div>
            <el-select v-model="photoMode" @change="emitChange('photoMode', $event)" class="select-control">
              <el-option label="等时间隔拍照" value="time" />
              <el-option label="等距离拍照" value="distance" />
            </el-select>
          </div>
        </el-collapse-item>
      </el-collapse>

      <!-- <div class="action-row">
        <el-button type="primary" @click="$emit('generate-route')">生成航线</el-button>
        <el-button type="success" @click="$emit('start-flight')">开始飞行</el-button>
        <el-button type="warning" @click="$emit('stop-flight')">停止飞行</el-button>
      </div> -->
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue';
import { useFlightStore } from './flightStore';

// 添加props定义
const props = defineProps({
  polygonArea: {
    type: Number,
    default: 0
  },
  length: {
    type: Number,
    default: 0
  },
  time: {
    type: Number,
    default: 0
  },
  points: {
    type: Number,
    default: 0
  }
});
const emit = defineEmits(['generate-route','start-flight','stop-flight','set-reference','reset-reference','update']);

const store = useFlightStore();

// draggable vertical position (px)
import { ref as vueRef, onBeforeUnmount } from 'vue';
const top = vueRef(0);
const left = vueRef(0);
const dragging = vueRef(false);
let startY = 0;
let startTop = 0;

// 添加测区高度的计算属性
const areaTopHeight = computed({ get: () => store.areaTopHeight, set: (v) => store.setAreaTopHeight(v) });
const areaBottomHeight = computed({ get: () => store.areaBottomHeight, set: (v) => store.setAreaBottomHeight(v) });

// 添加修改测区高度的方法
const changeAreaTopHeight = (delta) => { store.setAreaTopHeight(Math.max(store.areaBottomHeight, store.areaTopHeight + delta)); };
const changeAreaBottomHeight = (delta) => { store.setAreaBottomHeight(Math.max(0, Math.min(store.areaTopHeight, store.areaBottomHeight + delta))); };

const panelStyle = computed(() => ({
  position: 'absolute',
  top: `${top.value}px`,
  left: `${left.value}px`,
  zIndex: 1200,
  width: '360px',
  height: '100vh'
}));

const onPointerMove = (e) => {
  if (!dragging.value) return;
  const clientY = (e.touches && e.touches[0]) ? e.touches[0].clientY : e.clientY;
  const dy = clientY - startY;
  top.value = Math.max(6, startTop + dy);
};

const onPointerUp = () => {
  dragging.value = false;
  window.removeEventListener('mousemove', onPointerMove);
  window.removeEventListener('mouseup', onPointerUp);
  window.removeEventListener('touchmove', onPointerMove);
  window.removeEventListener('touchend', onPointerUp);
};

const onPointerDown = (e) => {
  dragging.value = true;
  startY = (e.touches && e.touches[0]) ? e.touches[0].clientY : e.clientY;
  startTop = top.value;
  window.addEventListener('mousemove', onPointerMove);
  window.addEventListener('mouseup', onPointerUp);
  window.addEventListener('touchmove', onPointerMove, { passive: false });
  window.addEventListener('touchend', onPointerUp);
};

onBeforeUnmount(() => {
  onPointerUp();
});

const selectedCam = computed({
  get: () => store.selectedCam,
  set: (v) => store.setSelectedCam(v)
});

const routeDirection = computed({
  get: () => store.routeDirection,
  set: (v) => store.setRouteDirection(v)
});

const startPos = computed({
  get: () => store.startPos,
  set: (v) => store.setStartPos(v)
});

const finishAction = computed({
  get: () => store.finishAction,
  set: (v) => store.setFinishAction(v)
});

const advancedOpen = ['1'];

const takeoffSpeed = computed({
  get: () => store.takeoffSpeed,
  set: (v) => store.setTakeoffSpeed(v)
});

const lateralOverlap = computed({
  get: () => store.lateralOverlap,
  set: (v) => store.setLateralOverlap(v)
});

const forwardOverlap = computed({
  get: () => store.forwardOverlap,
  set: (v) => store.setForwardOverlap(v)
});

const coverage = computed({
  get: () => store.coverage,
  set: (v) => store.setCoverage(v)
});

const coverAngle = computed({
  get: () => store.coverAngle,
  set: (v) => store.setCoverAngle(v)
});

const photoMode = computed({
  get: () => store.photoMode,
  set: (v) => store.setPhotoMode(v)
});

const gsd = computed({ get: () => store.gsd, set: (v) => store.setGsd(v) });
const gsdIr = computed({ get: () => store.gsdIr, set: (v) => store.setGsdIr(v) });
const distance = computed({ get: () => store.distance, set: (v) => store.setDistance(v) });
const takeOffSecurityHeight = computed({ get: () => store.takeOffSecurityHeight, set: (v) => store.settakeOffSecurityHeight(v) });
const flySpeed = computed({ get: () => store.flySpeed, set: (v) => store.setFlySpeed(v) });

const selectCam = (c) => { selectedCam.value = c; };
const changeGsd = (delta) => { store.setGsd(Math.max(0.1, +(store.gsd + delta).toFixed(2))); };
const changeGsdIr = (delta) => { store.setGsdIr(Math.max(0.1, +(store.gsdIr + delta).toFixed(2))); };
const changeDistance = (delta) => { store.setDistance(Math.max(0, store.distance + delta)); };
const changetakeOffSecurityHeight = (delta) => { store.settakeOffSecurityHeight(Math.max(0, store.takeOffSecurityHeight + delta)); };
const changeFlySpeed = (delta) => { store.setFlySpeed(Math.max(0.1, +(store.flySpeed + delta).toFixed(1))); };
const changeTakeoffSpeed = (d) => { store.setTakeoffSpeed(Math.max(1, store.takeoffSpeed + d)); };
const changeLatOverlap = (d) => { store.setLateralOverlap(Math.min(100, Math.max(0, store.lateralOverlap + d))); };
const changeLonOverlap = (d) => { store.setForwardOverlap(Math.min(100, Math.max(0, store.forwardOverlap + d))); };
const changeCoverage = (d) => { store.setCoverage(Math.min(100, Math.max(0, store.coverage + d))); };

const emitChange = (key, val) => {
  emit('update', { [key]: val });
};
</script>
<style scoped>
.flight-panel {
  display: flex;
  /* position: relative; */
  /* left: 100px; */
  height: 100%;
  flex-direction: column;
  background: #1a1f2e;
  border-radius: 12px;
  box-shadow: 0 8px 32px rgba(0, 0, 0, 0.3);
  overflow: hidden;
  touch-action: none;
}

.panel-content {
  height: 100%;
  overflow-y: auto;
  padding: 16px;
  scrollbar-width: thin;
  scrollbar-color: #3b82f6 #1a1f2e;
}

.panel-content::-webkit-scrollbar {
  width: 6px;
}

.panel-content::-webkit-scrollbar-track {
  background: #1a1f2e;
}

.panel-content::-webkit-scrollbar-thumb {
  background-color: #3b82f6;
  border-radius: 3px;
  border: 2px solid #1a1f2e;
}

.header {
  font-size: 18px;
  font-weight: 700;
  color: #fff;
  margin-bottom: 20px;
  text-align: center;
}

.stats {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 12px;
  margin-bottom: 20px;
}

.stat-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  background: #1f2937;
  padding: 12px;
  border-radius: 8px;
}

.stat-icon {
  font-size: 16px;
  margin-bottom: 6px;
}

.stat-value {
  font-size: 14px;
  font-weight: 600;
  color: #fff;
  text-align: center;
}

.section {
  background: #1f2937;
  border-radius: 8px;
  padding: 16px;
  margin-bottom: 16px;
}

.section-title {
  color: #9ca3af;
  margin-bottom: 12px;
  font-size: 14px;
  font-weight: 500;
}

.section-content {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.reset-btn {
  color: #3b82f6 !important;
  font-size: 13px;
}

.btn-row {
  display: flex;
  gap: 12px;
}

.cam-btn {
  flex: 1;
  border-radius: 6px;
}

.gsd-group {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.gsd-row {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.gsd-label {
  color: #9ca3af;
  font-size: 13px;
}

.gsd-controls {
  display: flex;
  align-items: center;
  gap: 3px;
  /* flex-wrap: wrap; */
}

.gsd-value {
  flex: 1;
  min-width: 120px;
  text-align: center;
  font-size: 18px;
  font-weight: 700;
  color: #3b82f6;
}

.distance-container {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.distance-visual {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 12px;
  padding: 12px;
  background: #1a1f2e;
  border-radius: 6px;
}

.building-icon {
  font-size: 24px;
}

.distance-line {
  flex: 1;
  height: 2px;
  background: linear-gradient(to right, #3b82f6, #60a5fa);
  position: relative;
}

.distance-line::after {
  content: '';
  position: absolute;
  top: -4px;
  right: 0;
  width: 10px;
  height: 10px;
  background: #3b82f6;
  border-radius: 50%;
  border: 2px solid #fff;
}

.distance-label {
  position: absolute;
  top: -20px;
  left: 50%;
  transform: translateX(-50%);
  font-size: 12px;
  color: #9ca3af;
}

.distance-controls {
  display: flex;
  align-items: center;
  gap: 3px;
  /* flex-wrap: wrap; */
}

.distance-value {
  flex: 1;
  min-width: 80px;
  text-align: center;
  font-size: 20px;
  font-weight: 700;
  color: #3b82f6;
}

.height-controls {
  display: flex;
  align-items: center;
  gap: 3px;
  /* flex-wrap: wrap; */
}

.height-value {
  flex: 1;
  min-width: 80px;
  text-align: center;
  font-size: 20px;
  font-weight: 700;
  color: #3b82f6;
}

.asl-value {
  font-size: 16px;
  color: #9ca3af;
  text-align: center;
  padding: 8px;
  background: #1a1f2e;
  border-radius: 6px;
}

.select-control {
  width: 100%;
  background: #1a1f2e;
  border-color: #374151;
  color: #fff;
}

.select-control .el-input__inner {
  background: #1a1f2e;
  border-color: #374151;
  color: #fff;
}

.select-control .el-input__inner::placeholder {
  color: #6b7280;
}

.speed-row {
  display: flex;
  align-items: center;
  gap: 3px;
  /* flex-wrap: wrap; */
}

.speed-value {
  flex: 1;
  min-width: 80px;
  text-align: center;
  font-size: 18px;
  font-weight: 700;
  color: #3b82f6;
}

.collapse-panel {
  margin-top: 8px;
}

.collapse-panel .el-collapse-item__header {
  color: #9ca3af;
  background: #1a1f2e;
  border-radius: 6px 6px 0 0;
}

.collapse-panel .el-collapse-item__content {
  background: #1a1f2e;
  border-radius: 0 0 6px 6px;
  padding-bottom: 12px;
}

.adv-field {
  margin-bottom: 16px;
}

.adv-grid {
  display: grid;
  grid-template-columns: 1fr;
  gap: 12px;
  margin-bottom: 16px;
}

.adv-grid > div {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.label {
  color: #9ca3af;
  font-size: 13px;
}

.small-speed,
.small-controls {
  display: flex;
  align-items: center;
  gap: 8px;
}

.takeoff-value,
.percent {
  min-width: 60px;
  text-align: center;
  color: #fff;
  font-weight: 500;
}

.angle-val {
  text-align: right;
  color: #9ca3af;
  font-size: 13px;
  margin-top: 4px;
}

.action-row {
  display: flex;
  flex-direction: column;
  gap: 10px;
  margin-top: 20px;
}

.action-row .el-button {
  border-radius: 6px;
  font-weight: 500;
}

/* Custom button styles for small buttons */
:deep(.el-button--mini) {
  padding: 4px 8px;
  font-size: 12px;
  border-radius: 4px;
  background: #1a1f2e;
  border-color: #374151;
  color: #fff;
}

:deep(.el-button--mini:hover) {
  background: #374151;
  border-color: #4b5563;
}

:deep(.el-button--primary:disabled) {
  background: #1f2937;
  border-color: #374151;
  color: #6b7280;
}
</style>