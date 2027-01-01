<template>
  <aside class="flight-panel command-controls" :class="{ closed: !open }">
    <button class="drawer-toggle" type="button" :aria-label="open ? '收起立面航线' : '展开立面航线'"
      :aria-expanded="open" @click="open = !open">
      <el-icon><ArrowLeft v-if="open"/><ArrowRight v-else/></el-icon>
    </button>
    <div class="panel-content" :inert="!open || undefined">
      <h2>立面航线</h2>
      <section class="stats" aria-label="航线统计" aria-live="polite">
        <div><span><el-icon><FullScreen/></el-icon>测区面积</span><strong>{{ polygonArea.toFixed(2) }} <small>m²</small></strong></div>
        <div><span><el-icon><Guide/></el-icon>航线长度</span><strong>{{ (length / 1000).toFixed(2) }} <small>km</small></strong></div>
        <div><span><el-icon><Timer/></el-icon>预计用时</span><strong>{{ Math.round(time * 60) }} <small>s</small></strong></div>
        <div><span><el-icon><Location/></el-icon>航点数量</span><strong>{{ points }} <small>个</small></strong></div>
      </section>
      <slot name="drawing" />
      <div class="section">
        <div class="section-title">选择镜头</div>
        <div class="btn-row">
          <el-button :aria-pressed="selectedCam==='vis'" @click="selectCam('vis')" class="cam-btn">可见光</el-button>
          <el-button :aria-pressed="selectedCam==='ir'" @click="selectCam('ir')" class="cam-btn">红外</el-button>
        </div>
      </div>

      <div class="gsd-group section">
        <div class="gsd-row">
          <div class="gsd-label">GSD(可见光)</div>
          <div class="gsd-controls">
            <el-button size="small" @click="changeGsd(-1)">-1</el-button>
            <el-button size="small" @click="changeGsd(-0.1)">-0.1</el-button>
            <div class="gsd-value">{{ gsd.toFixed(2) }} cm/pixel</div>
            <el-button size="small" @click="changeGsd(0.1)">+0.1</el-button>
            <el-button size="small" @click="changeGsd(1)">+1</el-button>
          </div>
        </div>
        <div class="gsd-row">
          <div class="gsd-label">GSD(红外)</div>
          <div class="gsd-controls">
            <el-button size="small" @click="changeGsdIr(-1)">-1</el-button>
            <el-button size="small" @click="changeGsdIr(-0.1)">-0.1</el-button>
            <div class="gsd-value">{{ gsdIr.toFixed(2) }} cm/pixel</div>
            <el-button size="small" @click="changeGsdIr(0.1)">+0.1</el-button>
            <el-button size="small" @click="changeGsdIr(1)">+1</el-button>
          </div>
        </div>
      </div>

      <div class="section">
        <div class="section-title">相对被摄面距离</div>
        <div class="distance-container">
          <div class="distance-visual">
            <div class="building-icon"><el-icon><OfficeBuilding/></el-icon></div>
            <div class="distance-line"></div>
            <div class="camera-icon"><el-icon><VideoCamera/></el-icon></div>
            <div class="distance-label">相对测区距离</div>
          </div>
          <div class="distance-controls">
            <el-button size="small" @click="changeDistance(-10)">-10</el-button>
            <el-button size="small" @click="changeDistance(-1)">-1</el-button>
            <div class="distance-value">{{ distance }} m</div>
            <el-button size="small" @click="changeDistance(1)">+1</el-button>
            <el-button size="small" @click="changeDistance(10)">+10</el-button>
          </div>
        </div>
      </div>

      <div class="section">
        <div class="section-title">安全起飞高度</div>
        <div class="height-controls">
          <el-button size="small" @click="changetakeOffSecurityHeight(-100)">-100</el-button>
          <el-button size="small" @click="changetakeOffSecurityHeight(-10)">-10</el-button>
          <div class="height-value">{{ takeOffSecurityHeight }} m</div>
          <el-button size="small" @click="changetakeOffSecurityHeight(10)">+10</el-button>
          <el-button size="small" @click="changetakeOffSecurityHeight(100)">+100</el-button>
        </div>
      </div>

      <div class="section">
        <div class="section-title">测区底部高度 (ASL)</div>
        <div class="height-controls">
          <el-button size="small" @click="changeAreaBottomHeight(-100)">-100</el-button>
          <el-button size="small" @click="changeAreaBottomHeight(-10)">-10</el-button>
          <div class="height-value">{{ areaBottomHeight }} m</div>
          <el-button size="small" @click="changeAreaBottomHeight(10)">+10</el-button>
          <el-button size="small" @click="changeAreaBottomHeight(100)">+100</el-button>
        </div>
      </div>

      <div class="section">
        <div class="section-title">测区顶部高度 (ASL)</div>
        <div class="height-controls">
          <el-button size="small" @click="changeAreaTopHeight(-100)">-100</el-button>
          <el-button size="small" @click="changeAreaTopHeight(-10)">-10</el-button>
          <div class="height-value">{{ areaTopHeight }} m</div>
          <el-button size="small" @click="changeAreaTopHeight(10)">+10</el-button>
          <el-button size="small" @click="changeAreaTopHeight(100)">+100</el-button>
        </div>
      </div>

      <div class="section">
        <div class="section-title">航线方向</div>
        <el-select v-model="routeDirection" placeholder="选择方向" @change="emitChange('routeDirection', $event)" class="select-control" popper-class="command-controls">
          <el-option label="水平方向" value="horizontal" />
          <el-option label="竖直方向" value="vertical" />
        </el-select>
      </div>

      <div class="section">
        <div class="section-title">侧面航线速度</div>
        <div class="speed-row">
          <el-button size="small" @click="changeFlySpeed(-1)">-1</el-button>
          <el-button size="small" @click="changeFlySpeed(-0.5)">-0.5</el-button>
          <div class="speed-value">{{ flySpeed.toFixed(1) }} m/s</div>
          <el-button size="small" @click="changeFlySpeed(0.5)">+0.5</el-button>
          <el-button size="small" @click="changeFlySpeed(1)">+1</el-button>
        </div>
      </div>

      <div class="section">
        <div class="section-title">航线起始位置</div>
        <el-select v-model="startPos" @change="emitChange('startPos', $event)" class="select-control" popper-class="command-controls">
          <el-option label="底部" value="bottom" />
          <el-option label="顶部" value="top" />
        </el-select>
      </div>

      <div class="section">
        <div class="section-title">完成动作</div>
        <el-select v-model="finishAction" @change="emitChange('finishAction', $event)" class="select-control" popper-class="command-controls">
          <el-option label="自动返航" value="rth" />
          <el-option label="悬停" value="hover" />
        </el-select>
      </div>

      <el-collapse v-model="advancedOpen" class="collapse-panel">
        <el-collapse-item name="1" title="高级设置">
          <div class="adv-field">
            <div class="label">起飞速度</div>
            <div class="small-speed">
              <el-button size="small" @click="changeTakeoffSpeed(-1)">-</el-button>
              <div class="takeoff-value">{{ takeoffSpeed }} m/s</div>
              <el-button size="small" @click="changeTakeoffSpeed(1)">+</el-button>
            </div>
          </div>

          <div class="adv-grid">
            <div>
              <div class="label">旁向重叠率</div>
              <div class="small-controls">
                <el-button size="small" @click="changeLatOverlap(-1)">-1</el-button>
                <div class="percent">{{ lateralOverlap }}%</div>
                <el-button size="small" @click="changeLatOverlap(1)">+1</el-button>
              </div>
            </div>
            <div>
              <div class="label">航向重叠率</div>
              <div class="small-controls">
                <el-button size="small" @click="changeLonOverlap(-1)">-1</el-button>
                <div class="percent">{{ forwardOverlap }}%</div>
                <el-button size="small" @click="changeLonOverlap(1)">+1</el-button>
              </div>
            </div>
            <div>
              <div class="label">航线覆盖率</div>
              <div class="small-controls">
                <el-button size="small" @click="changeCoverage(-1)">-1</el-button>
                <div class="percent">{{ coverage }}%</div>
                <el-button size="small" @click="changeCoverage(1)">+1</el-button>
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
            <el-select v-model="photoMode" @change="emitChange('photoMode', $event)" class="select-control" popper-class="command-controls">
              <el-option label="等时间隔拍照" value="time" />
              <el-option label="等距离拍照" value="distance" />
            </el-select>
          </div>
        </el-collapse-item>
      </el-collapse>

    </div>
    <footer :inert="!open || undefined"><slot name="actions" /></footer>
  </aside>
</template>

<script setup>
import { computed, ref } from 'vue';
import { FullScreen, Guide, Timer, Location, ArrowLeft, ArrowRight, OfficeBuilding, VideoCamera } from '@element-plus/icons-vue'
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

const open = ref(true)

// 添加测区高度的计算属性
const areaTopHeight = computed({ get: () => store.areaTopHeight, set: (v) => store.setAreaTopHeight(v) });
const areaBottomHeight = computed({ get: () => store.areaBottomHeight, set: (v) => store.setAreaBottomHeight(v) });

// 添加修改测区高度的方法
const changeAreaTopHeight = (delta) => { store.setAreaTopHeight(Math.max(store.areaBottomHeight, store.areaTopHeight + delta)); };
const changeAreaBottomHeight = (delta) => { store.setAreaBottomHeight(Math.max(0, Math.min(store.areaTopHeight, store.areaBottomHeight + delta))); };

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

const advancedOpen = ref(['1']);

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
  position:absolute; inset:0 auto 0 0; z-index:10; width:min(360px,calc(100% - 36px));
  display:flex; flex-direction:column; transition:transform .18s ease;
  background:var(--command-panel); color:var(--command-text);
  border-right:1px solid var(--command-border); font-size:14px; line-height:1.5;
  font-variant-numeric:tabular-nums;
}
.closed { transform:translateX(-100%); }
.drawer-toggle { position:absolute; left:100%; top:calc(50% - 24px); width:24px; height:48px;
  background:var(--command-panel); color:var(--command-accent); border:0; border-radius:0 8px 8px 0; cursor:pointer; }
.panel-content { overflow:auto; flex:1; padding:16px; overscroll-behavior:contain;
  scrollbar-width:thin; scrollbar-color:var(--command-accent) var(--command-panel); }
h2 { margin:0 0 16px; font-size:18px; text-align:center; font-weight:700; }
.stats, .btn-row { display:grid; grid-template-columns:repeat(2,minmax(0,1fr)); gap:10px; }
.stats { margin-bottom:16px; }
.stats div { display:grid; justify-items:center; gap:4px; padding:10px 2px; border-radius:var(--command-radius); background:var(--command-raised); }
.stats span { display:flex; align-items:center; gap:6px; color:var(--command-muted); font-size:13px; }
.stats .el-icon { color:var(--command-accent); font-size:16px; }
.stats strong { font-size:17px; font-weight:600; }
.stats small { font-size:13px; font-weight:500; }
.section { padding:14px; margin-bottom:14px; background:var(--command-raised); border-radius:var(--command-radius); }
.section-title,.label,.gsd-label { color:var(--command-muted); margin-bottom:8px; }
.gsd-row + .gsd-row,.adv-grid > div,.adv-field { margin-top:14px; }
.btn-row button,.section button,.adv-grid button,.adv-field button {
  margin:0; min-width:0; height:32px; padding:3px; font-size:13px; color:var(--command-text);
  background:var(--command-panel); border:1px solid var(--command-border); border-radius:var(--command-radius);
}
.btn-row button[aria-pressed=true],.panel-content button:hover {
  background:var(--command-accent-soft); border-color:var(--command-accent); color:var(--command-accent);
}
.gsd-controls,.height-controls,.distance-controls,.speed-row,.small-controls,.small-speed {
  display:grid; grid-template-columns:repeat(2,minmax(0,1fr)) minmax(76px,2.4fr) repeat(2,minmax(0,1fr));
  text-align:center; align-items:center; gap:6px; font:600 18px/1.25 "Segoe UI",sans-serif; color:var(--command-accent);
}
.small-controls,.small-speed { grid-template-columns:1fr 2fr 1fr; }
.distance-visual { display:flex; align-items:center; gap:9px; padding:10px; margin-bottom:8px;
  background:var(--command-panel); color:var(--command-accent); border-radius:var(--command-radius); font-size:19px; }
.distance-line { height:1px; flex:1; background:currentColor; }
.distance-label { font-size:12px; color:var(--command-muted); }
.collapse-panel { --el-collapse-header-bg-color:var(--command-panel); --el-collapse-content-bg-color:var(--command-panel);
  --el-collapse-header-text-color:var(--command-text); --el-collapse-content-text-color:var(--command-text);
  --el-collapse-border-color:var(--command-border); }
.angle-val { text-align:center; color:var(--command-accent); }
footer { padding:12px 16px; border-top:1px solid var(--command-border); display:flex; gap:8px; }
</style>
