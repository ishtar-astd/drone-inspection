<script setup>
import { ref, onMounted, onUnmounted, watch } from 'vue';
import minio from '../../../../components/minIO/minIO.vue';
import downloadRoute from '../../../../components/pilotRoute/LmakeSavePilotRoute.vue';
import shpTable from '../../../../components/shp/showShpTable.vue';
import useLineStore from '@/store/editOrOnduty/line';
import useModeChangeStore from './changeMode';
import * as ElementPlusIconsVue from '@element-plus/icons-vue';
import shpKmzMakers from '@/components/shp/downloadKMZFile.vue';
import handleClick from '@/utils/Generator/getKMZToGCJ02';
import { ElMessage, ElLoading } from 'element-plus';
import { getModifyRouter } from '@/utils/routeModel/ModifyModel';
import { gcj02towgs84 } from '@/vendors/coordtransform';
import waypointFlight from './droneRoute/waypointFlight.vue';
import MQTT from 'mqtt';
import InspectionPhotos from '../../InspectionPhotos.vue'
import { clock } from '../../useInspectionPlayback'
import record from '../../inspection-video.json'
import { points } from '../../inspectionSession'
const props = defineProps({ inspection: Boolean })
defineEmits(['draw','fly','preview'])
import { ipConfig, SN } from '@/types/ip_sn';
import { uuidv4 } from '@/utils/uuid';

// 航线坐标转换相关
const GCJ02ToWGS84System = (pointList) => {
  const wgs84Coords = pointList.map((coord) => gcj02towgs84(coord[0], coord[1]));
  return wgs84Coords;
};

// 状态管理相关
const lineStore = useLineStore();
const modeChangeStore = useModeChangeStore();
const settingHeight = ref(100);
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
const client = props.inspection ? null : MQTT.connect(
  `ws://${ipConfig.ip}:8083/mqtt`,
  MQTT_OPTIONS
);

// 原有功能方法
// const updateDockRoute2 = () => {
//   const wgs84Coords = GCJ02ToWGS84System(lineStore.pointList);
//   lineStore.dockPoints = wgs84Coords;
// };

const downloadKmz = (pointList) => {
  if (pointList.length === 0) {
    ElMessage.error('请先绘制航线');
    return;
  }
  handleClick(pointList);
};

// 新加本地推流





// 切换页面
const changePage = ()=>{
  // if(lineStore.pointList.length === 0){
  //   ElMessage.error('请先绘制航线')
  //   return
  // }
  // console.log('上传状态到py后端')
  // axios.get(`http://${ipConfig.ip}:8004/open_status/`, {

  // })
  // .then(response => {
  //   console.log('后端响应:', response.data)
  //   ElMessage.success('开始识别视频。。。')
  // })
  // .catch(error => {
  //   console.error('上传失败:', error.response?.data || error.message)
  //   ElMessage.error('状态上传失败')
  // })
  const wgs84Coords = GCJ02ToWGS84System(lineStore.pointList)
  lineStore.dockPoints = wgs84Coords
  console.log('当前航线点坐标:', lineStore.dockPoints)
  localStorage.setItem('dockPoints', JSON.stringify(lineStore.dockPoints))
  lineStore.is_edit = !lineStore.is_edit
  console.log('是否处于编辑模式:', lineStore.is_edit)
  localStorage.setItem('is_edit', lineStore.is_edit)
}

// MQTT相关方法
// 航线任务上传
const sendTaskPrepare = () => {
  // if (lineStore.pointList.length === 0) {
  //   ElMessage.error('请先绘制航线');
  //   return;
  // }
  // console.log('上传状态到py后端')
  // axios.get(`http://${ipConfig.ip}:8004/open_status/`, {

  // })
  // .then(response => {
  //   console.log('后端响应:', response.data)
  //   ElMessage.success('开始识别视频。。。')
  // })
  // .catch(error => {
  //   console.error('上传失败:', error.response?.data || error.message)
  //   ElMessage.error('状态上传失败')
  // })
  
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

// 测试直播
const TestStream = () => {

   // 你的网关 SN
const SRS_SERVER_IP = ipConfig.srsIp || '127.0.0.1'; // SRS 服务器 IP
const UID = 50000;
const CAMERA_INDEX = '39'; // 摄像头索引
const VIDEO_QUALITY = 0; // 0=低, 1=中, 2=高

// 生成唯一 tid
const generateTid = () => {
  return uuidv4();
};
  

  const urlParams = 'rtmp://127.0.0.1:8080/live'

  // 3. 构造 video_id
  const videoId = `+var(n,x)+/176-0-0/normal-0`;
  // const videoId = `+var(n,x)+`;

  // 4. 构造消息体
  const payload = {
    "bid": bid.value,
    "tid": generateTid(),
    "timestamp": Date.now(),
    "method": 'live_start_push',
    "data": {
      "url": urlParams,     // 查询字符串
      "url_type": 1,                   // 0 = RTMP
      "video_id": videoId,
      "video_quality": VIDEO_QUALITY,
    },
  };
console.log('payload', payload)
  client.publish(
    `thing/product/${GATEWAY_SN}/services`,
    JSON.stringify(payload),
    { "qos": 1 },
    (err) => {
      if (err) {
        console.error("[开始直播时失败]", err);
        ElMessage.error('开始直播失败');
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

// 消息监听
client?.on('message', (topic, message) => {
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
client?.on('connect', () => {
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

client?.on('reconnect', () => console.log("[MQTT 重连中]"));
client?.on('error', (err) => console.error("[MQTT 错误]", err));
client?.on('close', () => console.error("[MQTT 已断开]"));

// 组件生命周期
let heartbeat
onMounted(() => {
  if (client) heartbeat = setInterval(sendHeartbeat, 20000);
 
});

onUnmounted(() => {
  clearInterval(heartbeat)
  client?.end();
  console.log("[MQTT 已销毁]");
});
</script>

<template>
  <BorderBox13 :class="{ 'inspection-panel': inspection }" style="position: absolute; top: 0.7%; right: 0px; font-family: 'Arial', sans-serif; background-color: color-mix(in srgb, var(--command-panel) 80%, transparent); padding: 10px; width:18.8%; height: 99%; border-radius: 8px; box-shadow: 0 4px 8px rgba(0, 0, 0, 0.1); overflow: hidden;overflow-y: auto;">
    <div class="statusBar">
      <div class="file">
        <el-button type="primary" @click="downloadKmz(lineStore.pointList)">下载航线文件</el-button>
        <minio/>
      </div>
      <div class="shp">
        <shpTable />
      </div>
      <div class="route-files" style="display: flex;align-items: center;justify-content: center;width: 91.4%;position:absolute;top: 25%;">
        <shpKmzMakers/>
        <el-button type="primary" style="margin-left: 3%;" @click="getModifyRouter(inspection ? lineStore.pointList : GCJ02ToWGS84System(lineStore.pointList),inspection ? lineStore.globalRouteHeight : settingHeight)">生成模拟json</el-button>
      </div>
      <div class="info">
        <span v-if="lineStore.lineLength">航线长度: <strong>{{ lineStore.lineLength.toFixed(4)*1000 }}</strong>米</span>
        <span v-else>航线长度: <strong>0.000</strong>米</span>
        <br />
        <!-- <span>航线方向：{{ lineStore.isClockwise }}</span> -->
        <br />
        <span v-if="lineStore.pointList.length>0">航点数量：{{ lineStore.pointList.length}} 个</span>
        <span v-else>航点数量：0 个</span>
        <br />
        <!-- <span v-if="lineStore.longitude">新增经度：{{ lineStore.longitude }} °</span>
        <span v-else>新增经度：0.0 °</span> -->
        <br />
        <!-- <span v-if="lineStore.latitude">新增纬度：{{ lineStore.latitude }} °</span>
        <span v-else>新增纬度：0.0 °</span> -->
        <br />
        <!-- 状态提示 -->
        <span v-if="uploadStatus" style="color:#409EFF">{{ uploadStatus }}</span>
        
      </div>
    </div>
    <div v-if="inspection" class="inspection-actions">
      <el-button type="primary" @click="$emit('draw')">绘制范围</el-button>
      <InspectionPhotos/>
      <el-button type="primary" :disabled="!points.length" @click="$emit('fly')">模拟起飞</el-button>
      <el-button class="clip-preview" @click="$emit('preview')">
        <el-icon><ElementPlusIconsVue.VideoPlay/></el-icon>预览巡检视频　{{ clock(record.frames / record.fps) }}
      </el-button>
      <RouterLink class="import-video" to="/planeRoute/video-inspection">导入视频检测</RouterLink>
    </div>
    <div class="route-settings" style="position: absolute;left: 0px;top: 27%;">
      <waypointFlight :inspection="inspection"/>
      <div v-if="!inspection">
        <el-button 
          type="primary" 
          @click="sendTaskPrepare" 
          :loading="isUploading"
          style="position:absolute;margin-left: 5%;width:40% ;bottom: -15px;z-index: 9px;"
          :disabled="isUploading"
        >
          上传航线
        </el-button>
        <!-- <el-button 
          type="primary" 
          @click="sendTaskExecute" 
          style="position:absolute;margin-left: 55%;width:40% ;bottom: -15px;z-index: 9px;"
          :disabled="!isExecutable || isUploading"
        >
          执行航线
        </el-button> -->
        <el-button type="primary" @click="changePage" style="position:absolute;margin-left: 30%;width:40% ;bottom: -15px;z-index: 9px;">切换页面</el-button> 
        <el-button type="primary" @click="sendTaskExecute" style="position:absolute;margin-left: 50%;width:40% ;bottom: -15px;z-index: 9px;">执行任务</el-button>
        
        <!-- <button @click="startPushStream" :disabled="!selectedFile">开始推流</button> -->
      </div>
    </div>
  </BorderBox13>
</template>

<style scoped>
.statusBar {
  position: absolute;
  overflow-y: auto;
  text-align: center;
  top: 0px;
  left: -3px;
  width: 260px;
  height: 98%;
  opacity: 0.98;
  resize: none;
  overflow: hidden;
  cursor: move;
  color: white;
}
.slider-demo-block {
  position: absolute;
  display: flex;
  flex-flow: wrap;
  top: 43%;
  width:90%;
  max-width: 600px;
  display: flex;
  align-items: center;
}
.slider-demo-block .el-slider {
  margin-top: 0;
  margin-left: 10px;
}
.file{
  margin:5px;
  margin-top: 15px;
  display: flex;
  align-items: center;
  justify-content: center;
}
.info{
  padding-left:25px;
  text-align: left;
  margin-top: 10px;
}
.shp{
  margin:5px;
  display: flex;
  align-items: center;
  justify-content: center;
  margin-top: 0px;
  left: -53px;
}

.inspection-panel { min-width:252px; }
.inspection-panel .statusBar { position:relative; width:100%; height:auto; overflow:visible; left:0; cursor:default; }
.inspection-panel .info { padding:4px 10px; margin-top:8px; line-height:1; }
.inspection-panel .info br:nth-last-of-type(-n+2) { display:none }
.inspection-panel .route-files { position:static !important; width:100% !important; margin:8px 0; }
.inspection-panel .statusBar { display:flex; flex-direction:column }
.inspection-panel .route-files { order:1 }
.inspection-panel .file { margin:6px 0 }
.inspection-panel .route-settings { position:static !important; }
.inspection-panel :deep(.routeInfo) { width:100%; margin:0; padding:0; }
.inspection-actions { display:grid; grid-template-columns:1fr 1fr; gap:6px; margin:8px 0 0; }
.inspection-actions .el-button { margin:0; padding:0 6px; }
.inspection-actions .el-button:nth-last-child(-n+2) { grid-column:span 2; }
.inspection-actions .clip-preview { color:var(--command-accent); background:var(--command-raised); border-color:var(--command-border); }
.clip-preview .el-icon { margin-right:6px; }
.import-video { grid-column:span 2; text-align:center; padding:8px; color:var(--command-accent); border:1px solid var(--command-border); background:var(--command-raised); border-radius:4px; font-size:14px; text-decoration:none; }
</style>
