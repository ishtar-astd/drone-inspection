<script setup>
import { ref, computed, watch, onUnmounted } from 'vue';
import minio from '../../../../components/minIO/minIO.vue';
import shpTable from '../../../../components/shp/showShpTable.vue';
import useLineStore from '@/store/editOrOnduty/line';
import shpKmzMakers from '@/components/shp/downloadKMZFile.vue';
import handleClick from '@/utils/Generator/getKMZToGCJ02';
import { ElMessage } from 'element-plus';
import { getModifyRouter } from '@/utils/routeModel/ModifyModel';
import waypointFlight from './droneRoute/waypointFlight.vue';
import MQTT from 'mqtt';
import InspectionPhotos from '../../InspectionPhotos.vue'
import { clock } from '../../useInspectionPlayback'
import record from '../../inspection-video.json'
import { points } from '../../inspectionSession'
import { EditPen, Crop, VideoPlay, Position, FolderOpened, Upload, Download } from '@element-plus/icons-vue'
import RouteDialog from '@/views/AreaLineManager/RouteDialog.vue'
import { plannedRoute, downloadKml } from '@/views/AreaLineManager/routeFile'
const offline = import.meta.env.MODE === 'inspection'
const routeDialog = ref()
const tab = ref('flight')
const scrollArea = ref()
watch(tab, () => scrollArea.value?.scrollTo(0, 0))
const tabs = { flight:'航线参数', action:'航点动作', files:'文件与任务' }
const hasRoute = computed(() => points.value.length >= 2)
const connected = ref(false)
function saveRoute() {
  if (hasRoute.value) routeDialog.value.open(undefined, plannedRoute(lineStore.pointList, lineStore.globalRouteHeight, lineStore.heightMode))
}
function exportKml() {
  const data = plannedRoute(lineStore.pointList, lineStore.globalRouteHeight, lineStore.heightMode)
  downloadKml(data.line, '巡检航线')
}

defineEmits(['draw','fly','preview'])
import { ipConfig, SN } from '@/types/ip_sn';
import { uuidv4 } from '@/utils/uuid';

// 状态管理相关
const lineStore = useLineStore();
const isUploading = ref(false);
const isExecutable = ref(false);
const uploadStatus = ref('');

// MQTT 配置
const MQTT_OPTIONS = {
  "username": (import.meta.env.LOCAL_MQTT_USERNAME || ''),
  "password": (import.meta.env.LOCAL_MQTT_PASSWORD || ''),
  "clientId": `mqtt_${uuidv4().slice(0, 8)}`,
  "connectTimeout": 600000,
  "keepalive": 30,
  "clean": true,
  "reconnectPeriod": 3000,
  "resubscribe": true,
};

// 核心变量
const bid = ref(uuidv4());
const flight_id = ref(uuidv4());
let baseTid = uuidv4();
let timestamp = Date.now();
const GATEWAY_SN = SN.DOCK2_gateway;
let client
let heartbeat

function changePage() {
  lineStore.dockPoints = lineStore.pointList
  localStorage.setItem('dockPoints', JSON.stringify(lineStore.dockPoints))
  lineStore.is_edit = false
  localStorage.setItem('is_edit', 'false')
}

// MQTT相关方法
// 航线任务上传
const sendTaskPrepare = () => {
  // 显示上传中状态
  isUploading.value = true;
  uploadStatus.value = '任务上传中...';
  isExecutable.value = false;
  
  flight_id.value = uuidv4();
  timestamp = Date.now();
  const payload = {
    "bid": bid.value,
    "data": {
      "execute_time": timestamp + 6000,
      "exit_wayline_when_rc_lost": 0,
      "file": {
        "fingerprint": "a16d98f0c18eac5ca1196987a2752d21",
        "url": "http://127.0.0.1:9000/cloud/wayline/xzxtest.kmz"
      },
      "flight_id": flight_id.value,
      "flight_safety_advance_check": 1,
      "out_of_control_action": 0,
      "ready_conditions": {
        "battery_capacity": 90,
        "begin_time": timestamp + 6000,
        "end_time": timestamp + 600000,
      },
      "rth_altitude": 100,
      "simulate_mission": {
        "is_enable": 0,
        "latitude": 28.914304,
        "longitude": 115.824111
      },
      "task_type": 0,
      "wayline_precision_type": 0,
      "rth_mode": 1
    },
    "tid": `${baseTid}_prepare_${timestamp}`,
    "timestamp": timestamp,
    "method": "flighttask_prepare"
  };

  client.publish(
    `thing/product/${GATEWAY_SN}/services`,
    JSON.stringify(payload),
    { "qos": 1 },
    (err) => {
      if (err) {
        console.error("[任务准备失败]", err);
        ElMessage.error('任务上传失败');
        isUploading.value = false;
        uploadStatus.value = '';
      }
    }
  );
};

const sendTaskExecute = () => {
  if (!isExecutable.value) return;
  
  isUploading.value = true;
  uploadStatus.value = '任务执行中...';
  isExecutable.value = false;
  
  timestamp = Date.now();
  const payload = {
    "bid": bid.value,
    "data": { "flight_id": flight_id.value },
    "method": "flighttask_execute",
    "tid": `${baseTid}_execute_${timestamp}`,
    "timestamp": timestamp,
  };

  client.publish(
    `thing/product/${GATEWAY_SN}/services`,
    JSON.stringify(payload),
    { "qos": 1 },
    (err) => {
      if (err) {
        console.error("[任务执行失败]", err);
        ElMessage.error('任务执行失败');
        isUploading.value = false;
        uploadStatus.value = '';
      }
    }
  );
};

const sendTaskResourceReply = (originalMsg) => {
  const { tid: originalTid, bid: originalBid } = originalMsg;

  const payload = {
    "bid": originalBid,
    "data": {
      "result": 0,
      "output": {
        "file": {
          "fingerprint": "a16d98f0c18eac5ca1196987a2752d21",
          "url": "http://127.0.0.1:9000/cloud/wayline/xzxtest.kmz"
        },
      },
    },
    "tid": originalTid,
    "timestamp": Date.now(),
    "method": "flighttask_resource_get"
  };

  client.publish(
    `thing/product/${GATEWAY_SN}/requests_reply`,
    JSON.stringify(payload),
    { "qos": 1 },
    (err) => {
      if (err) {
        console.error("[资源响应失败]", err);
      }
    }
  );
};

const sendHeartbeat = () => {
  const payload = {
    "data": { "timestamp": Date.now() },
    "method": "heart_beat",
    "seq": Math.floor(Date.now() / 1000),
  };

  client.publish(
    `thing/product/${GATEWAY_SN}/drc/down`,
    JSON.stringify(payload),
    { "qos": 0 },
    (err) => {
      if (err) {
        console.error("[心跳失败]", err);
      }
    }
  );
};

const replyFlightTaskReady = (originalMsg) => {
  const { tid: originalTid, bid: originalBid } = originalMsg;
  
  const payload = {
    "bid": originalBid,
    "tid": originalTid,
    "method": "flighttask_ready",
    "timestamp": Date.now(),
    "data": { "result": 0 },
  };

  client.publish(
    `thing/product/${GATEWAY_SN}/events_reply`,
    JSON.stringify(payload),
    { "qos": 1 },
    (err) => {
      if (err) {
        console.error("[就绪回复失败]", err);
      }
    }
  );
};

// Planning and simulation stay disconnected until the operator explicitly connects.
function connectDevice() {
  if (client || offline) return
  client = MQTT.connect('ws://' + ipConfig.ip + ':8083/mqtt', MQTT_OPTIONS)
  uploadStatus.value = '正在连接设备…'
  client.on('connect', () => {
    connected.value = true
    uploadStatus.value = '设备已连接'
    clearInterval(heartbeat)
    heartbeat = setInterval(sendHeartbeat, 20000)
  })
  client.on('close', () => {
    connected.value = false
    isUploading.value = false
    isExecutable.value = false
    uploadStatus.value = '设备连接已断开'
    clearInterval(heartbeat)
  })
  // 消息监听
  client.on('message', (topic, message) => {
    const msg = JSON.parse(message.toString());
    console.log('[收到消息]', topic, msg);

    // 1. 任务准备响应
    if (topic.endsWith('services_reply') && msg["method"] === 'flighttask_prepare') {
      if (msg["data"]?.["result"] === 0) {
        console.log("[任务准备成功] 等待就绪通知...");
      } else {
        console.error("[任务准备失败]", msg["data"]?.["error_code"]);
        ElMessage.error('任务准备失败');
        isUploading.value = false;
        uploadStatus.value = '';
      }
    }

    // 2. 任务就绪通知
    if (topic.endsWith('events') && msg["method"] === 'flighttask_ready') {
      console.log("[任务准备就绪]");
      ElMessage.success('任务准备就绪');
      uploadStatus.value = '任务准备就绪';
      isUploading.value = false;
      isExecutable.value = true;
      replyFlightTaskReady(msg);
    }

    // 3. 资源获取请求
    if (topic.endsWith('requests') && msg["method"] === 'flighttask_resource_get') {
      console.log("[资源获取请求] 准备响应...");
      sendTaskResourceReply(msg);
    }

    // 4. 任务执行响应
    if (topic.endsWith('services_reply') && msg["method"] === 'flighttask_execute') {
      if (msg["data"]?.["result"] === 0) {
        console.log("[任务执行成功] 开始执行...");
        ElMessage.success('任务执行成功');
        uploadStatus.value = '任务执行成功';

        // 延迟2秒更新is_edit
        setTimeout(() => {
          lineStore.is_edit = !lineStore.is_edit;
          localStorage.setItem('is_edit', lineStore.is_edit);
          isUploading.value = false;
          uploadStatus.value = '';
        }, 2000);
      } else {
        console.error("[任务执行失败]", msg["data"]?.["error_code"]);
        ElMessage.error('任务执行失败');
        isUploading.value = false;
        uploadStatus.value = '';
      }
    }

    // 5. 心跳响应
    if (topic.endsWith('drc/up') && msg["method"] === 'heart_beat') {
      console.log("[心跳响应] 正常");
    }

    // 6. 处理空域警告
    if (topic.endsWith('events') && msg.method === 'airsense_warning' && msg.need_reply === 1) {
      console.log("[收到空域警告] 准备回复...");
      const replyMsg = {
        "bid": msg.bid,
        "tid": msg.tid,
        "method": "airsense_warning",
        "timestamp": Date.now(),
        "data": { "result": 0 }
      };
      client.publish(
        `thing/product/${GATEWAY_SN}/events_reply`,
        JSON.stringify(replyMsg),
        { qos: 1 },
        (err) => {
          if (err) {
            console.error("[空域警告回复失败]", err);
          }
        }
      );
    }
  });

  // MQTT连接管理
  client.on('connect', () => {
    console.log("[MQTT 已连接] 订阅主题...");
    const topics = [
      `thing/product/${GATEWAY_SN}/services_reply`,
      `thing/product/${GATEWAY_SN}/events`,
      `thing/product/${GATEWAY_SN}/requests`,
      `thing/product/${GATEWAY_SN}/drc/up`,
    ];

    topics.forEach(topic => {
      client.subscribe(topic, (err) => {
        if (err) {
          console.error(`[订阅失败] ${topic}`, err);
        } else {
          console.log(`[订阅成功] ${topic}`);
        }
      });
    });
  });

  client.on('reconnect', () => console.log("[MQTT 重连中]"));
  client.on('error', (err) => console.error("[MQTT 错误]", err));
  client.on('close', () => console.error("[MQTT 已断开]"));
}
onUnmounted(() => {
  clearInterval(heartbeat)
  client?.end();
  console.log("[MQTT 已销毁]");
});
</script>


<template>
  <aside class="planner command-controls" aria-label="航线配置">
    <header class="planner-head">
      <h2><el-icon><Position/></el-icon>航点航线</h2>
      <el-button :disabled="!hasRoute" :icon="Upload" @click="saveRoute">保存航线</el-button>
    </header>
    <div class="metrics" aria-live="polite">
      <div><span>航线长度</span><strong>{{ (lineStore.lineLength * 1000).toFixed(1) }}</strong> m</div>
      <div><span>航点数量</span><strong>{{ points.length }}</strong> 个</div>
    </div>
    <div class="draw-buttons pair">
      <el-button :icon="EditPen" @click="$emit('draw','polyline')">绘制航线</el-button>
      <el-button :icon="Crop" @click="$emit('draw','polygon')">绘制范围</el-button>
    </div>
    <nav aria-label="参数分组">
      <button v-for="(label,key) in tabs" :key="key" :aria-pressed="tab===key" @click="tab=key">{{ label }}</button>
    </nav>
    <div class="scroll-area" ref="scrollArea">
      <waypointFlight v-show="tab!=='files'" :section="tab"/>
      <section v-show="tab==='files'" class="file-tools">
        <h3>航线文件</h3>
        <div class="pair">
          <el-button :disabled="!hasRoute" :icon="Download" @click="exportKml">下载 KML</el-button>
          <el-button :disabled="!hasRoute" @click="getModifyRouter(lineStore.pointList,lineStore.globalRouteHeight)">导出模拟 JSON</el-button>
          <el-button v-if="!offline" :disabled="!hasRoute" @click="handleClick(lineStore.pointList.map(([x,y]) => [x,y,lineStore.globalRouteHeight]), true)">{{ lineStore.droneType === 91 ? '导出机场 TXT' : '下载模板 KMZ' }}</el-button>
          <minio v-if="!offline"/>
        </div>
        <RouterLink class="link" to="/lineAreaManage/line"><el-icon><FolderOpened/></el-icon>历史航线管理</RouterLink>
        <h3>Shapefile</h3>
        <shpTable/>
        <shpKmzMakers/>
        <template v-if="!offline">
          <h3>设备任务</h3>
          <p>设备任务使用预配置的 KMZ 文件，与当前模拟航线分开。</p>
          <p v-if="uploadStatus" role="status">{{ uploadStatus }}</p>
          <el-button v-if="!connected" @click="connectDevice">连接设备</el-button>
          <div v-else class="pair">
            <el-button @click="sendTaskPrepare" :loading="isUploading">上传航线</el-button>
            <el-button @click="sendTaskExecute" :disabled="!isExecutable || isUploading">执行任务</el-button>
            <el-button @click="changePage">切换页面</el-button>
          </div>
        </template>
      </section>
    </div>
    <footer>
      <div class="inspection-title">
        <h3>违建巡检</h3>
        <button class="clip-preview" @click="$emit('preview')">
          <el-icon><VideoPlay/></el-icon>预览巡检视频 <time>{{ clock(record.frames / record.fps) }}</time>
        </button>
      </div>
      <div class="pair">
        <InspectionPhotos/>
        <RouterLink class="import-video" to="/planeRoute/video-inspection">导入视频检测</RouterLink>
      </div>
      <el-button class="simulate" type="primary" :icon="Position" :disabled="!hasRoute" @click="$emit('fly')">模拟起飞</el-button>
    </footer>
    <RouteDialog ref="routeDialog"/>
  </aside>
</template>

<style scoped>
.planner {
  display:flex; flex-direction:column; min-height:0; min-width:0;
  background:var(--command-panel); border-left:1px solid var(--command-border);
  color:var(--command-text); font:14px/1.45 "Microsoft YaHei UI","PingFang SC",sans-serif;
  font-variant-numeric:tabular-nums;
}
.planner > :not(.scroll-area) { flex-shrink:0; }
.planner-head,.inspection-title { display:flex; align-items:center; justify-content:space-between; }
.planner-head { padding:13px 16px; border-bottom:1px solid var(--command-border); }
h2,h3 { color:inherit; margin:0; font-weight:600; }
h2 { display:flex; gap:8px; align-items:center; font-size:17px; }
h2 .el-icon,.clip-preview,.link { color:var(--command-accent); }
h3 { font-size:14px; }
.metrics { display:grid; grid-template-columns:1fr 1fr; padding:14px 16px; color:var(--command-muted); font-size:12px; }
.metrics div + div { border-left:1px solid var(--command-border); padding-left:24px; }
.metrics span { display:block; }
.metrics strong { color:var(--command-text); font:600 23px/1.35 "Segoe UI",sans-serif; margin-right:3px; }
.pair, .file-tools :deep(.shp) { display:grid; grid-template-columns:repeat(2,minmax(0,1fr)); gap:8px; }
.draw-buttons { padding:0 16px 8px; }
.planner :deep(.el-button) { margin:0; padding:0 10px; font:inherit; font-size:13px; }
.planner :deep(.el-button:not(.simulate)),.import-video,.planner :deep(.lBut) {
  background:var(--command-raised); border:1px solid var(--command-border);
  color:var(--command-text); border-radius:5px; height:32px; font-size:13px;
}
.planner :deep(.el-button:not(.is-disabled):not(.simulate):hover),.import-video:hover,.planner :deep(.lBut:hover) {
  border-color:var(--command-accent); color:var(--command-accent);
}
.planner :deep(.el-button.is-disabled) { opacity:.55; }
nav { display:flex; border-bottom:1px solid var(--command-border); }
button:not(.el-button) { cursor:pointer; font:inherit; padding:0; background:none; border:none; }
nav button { flex:1; color:var(--command-muted); height:42px; font-size:13px; }
nav button[aria-pressed="true"] { box-shadow:inset 0 -2px var(--command-accent); color:var(--command-accent); font-weight:600; }
nav button:hover { color:var(--command-accent-hover); }
.planner :focus-visible { outline:2px solid var(--command-accent); outline-offset:-2px; }
.scroll-area { min-height:0; flex:1; overflow:auto; scrollbar-width:thin; scrollbar-color:var(--command-border) transparent; }
.file-tools { display:grid; gap:12px; padding:16px; }
.file-tools h3:not(:first-child) { padding-top:14px; border-top:1px solid var(--command-border); }
.file-tools p { color:var(--command-muted); font-size:13px; }
.file-tools :deep(.el-button),.file-tools :deep(.lBut),.file-tools :deep(.el-upload) { width:100% !important; margin:0 !important; left:auto !important; }
.file-tools :deep(.showShp) { position:static; }
.file-tools :deep(.el-upload-list) { display:none; }
.link,.clip-preview,.import-video { display:flex; align-items:center; justify-content:center; gap:6px; text-decoration:none; font-size:13px; }
footer { padding:12px 16px 16px; border-top:1px solid var(--command-border); background:var(--command-header); }
.inspection-title { margin-bottom:12px; }
.simulate { width:100%; height:38px; margin-top:10px !important; font-weight:600 !important; }
.planner .simulate.is-disabled { color:var(--command-muted); background:var(--command-raised); border-color:var(--command-border); opacity:1; }
@media(max-height:720px) {
  .planner-head,.metrics,footer { padding-block:8px; }
  .metrics div { display:flex; align-items:baseline; gap:4px; }
  .metrics strong { font-size:17px; }
}
@media(max-width:780px) {
  .planner { border:0; }
  .scroll-area { flex:none; max-height:55dvh; }
}
</style>
