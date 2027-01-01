<script setup>
import useDockDRCStore from '@/store/editOrOnduty/dockDRC';
import { ref,watch ,defineEmits, onMounted, onBeforeUnmount} from 'vue';
import { BorderBox10 } from '@kjgl77/datav-vue3';
import useLineStore from '@/store/editOrOnduty/line';
import { detectionWsUrl } from '@/store/buildingInspection';
import { convertSecondsToTime } from '@/utils/times/secondTotime';
import axios from 'axios';


const emits = defineEmits(['takeOff'])
const lineStore = useLineStore();
const times = convertSecondsToTime(lineStore.lineLength/lineStore.velocity)
const dockStore = useDockDRCStore();
const droneType = ref('');  
const droneTypeOptions = [
  {
    value: '0',// 镜头值，通用平台值为91
    label: 'M3D'
  },
  {
    value: '1',
    label: 'M3TD'
  },
];
watch(droneType, newVal => {
  dockStore.droneSubType = newVal;
})
const RCLostActionType = ref('');
const RCLostActionTypeOptions = [
  {
    value: 'goBack',
    label: '返航。飞行器从失控位置飞向起飞点'
  },
  {
    value: 'landing',
    label: '降落。飞行器从失控位置原地降落'
  },
  {
    value: 'hover',
    label: '悬停。飞行器从失控位置悬停'
  }
];
watch(RCLostActionType, newVal => {
  dockStore.RCLostActionType = newVal;
})
const PointAltitude = ref(0);
watch(PointAltitude, newVal => {
  dockStore.PointAltitude = newVal;
})
const height = ref(0);
watch(height, newVal => {
  dockStore.height = newVal;
})
const BackAltitude = ref(0);
watch(BackAltitude, newVal => {
  dockStore.BackAltitude = newVal;
})
import MQTT from 'mqtt';
import { uuidv4 } from '@/utils/uuid';
import { ipConfig, SN } from '@/types/ip_sn';
// MQTT 配置信息
const options = {
  username: (import.meta.env.LOCAL_MQTT_USERNAME || ''),
  password: (import.meta.env.LOCAL_MQTT_PASSWORD || ''),
  clientId: 'mqttx_6b413e4c',
  connectTimeout: 600000,
  keepalive: 10,
  clean: true,
  reconnectPeriod: 3000,
  resubscribe: true,
};

// 创建 MQTT 客户端实例
const client = MQTT.connect(`ws://${ipConfig.ip}:8083/mqtt`, options);

// 创建 bid、tid 及 timestamp
const bid = uuidv4();
const tid = uuidv4();
const timestamp = () => new Date().getTime(); // 动态获取时间戳

const gatewaySN = SN.DOCK2_gateway;

// 一键起飞
const takeoffCommand = {
  "bid": bid,
  "data": {
    "commander_flight_height": 50, // 全局生效
    "commander_mode_lost_action": 1, // 指点飞行失控动作
    "commander_flight_mode": 1, // 设定高度飞行
    "flight_id": "ABDEAC21DCADDA",
    "max_speed": 5,
    "rc_lost_action": 0, // 悬停
    "rth_mode": 1, // 设定高度
    "rth_altitude": 50, // 返航高度
    "security_takeoff_height": 50,
    "target_height": 50, // 目标点高度
    "target_latitude": 28.717515202371395, // 目标点纬度
    "target_longitude": 115.81919164512811, // 目标点经度
    // "simulate_mission": {
    //   "is_enable": 0,
    //   "latitude": 28.717515202371395,
    //   "longitude": 115.81919164512811,
    // }
  },
  "tid": tid,
  "timestamp": timestamp(),
  "method": "takeoff_to_point"
};

// 一键起飞
const drcTakeOff = async () => {
  try {
    const topic = `thing/product/${gatewaySN}/services`;
    console.log('takeoffCommand', takeoffCommand);
    
    // 触发 takeoff 事件
    emits('takeOff');
    
    // 发送 MQTT 起飞指令
    client.publish(topic, JSON.stringify(takeoffCommand), { qos: 0 }, (err) => {
      if (err) {
        console.error('一键起飞失败', err);
      } else {
        console.log('一键起飞成功');
      }
    });
  } catch (error) {
    console.error('一键起飞过程中发生错误:', error);
    //ElMessage.error('一键起飞过程中发生错误');
  }
};

// 新增本地推流
// 获取 CSRF Token
let csrfToken = null
async function fetchCsrfToken() {
// const token = new use_CSRF_token()
  try {
    const response = await axios.get('/api/csrf/')
    csrfToken = response.data.csrfToken
    console.log("CSRF Token:", csrfToken)
    console.log("前端已写入token进pinia")
    // token.setCsrfToken(csrfToken)
  } catch (error) {
    console.error("Error fetching CSRF token:", error.response?.data || error.message)
  }

}

// WebSocket 相关
let detectionSocket = null
let detectionRetry;

// 推流相关
const selectedFile = ref(null)
const handleFileChange = (event) => {
  selectedFile.value = event.target.files[0]
}

const startPushStream = async () => {
  if (!detectionWsUrl || !selectedFile.value) return

  const formData = new FormData()
  formData.append('video', selectedFile.value)

  try {
    console.log("POST携带csrfToken:",csrfToken)
    const response = await axios.post('/api/push_stream/', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
        'X-CSRFToken': csrfToken
      },
      withCredentials: true,
      timeout: 60000 
    })

    alert('推流成功！')
    console.log(response.data)

    // 推流成功后启动检测
    startDetection()

  } catch (error) {
    alert('推流失败，请查看控制台日志')
    console.error(error)
  }
}

// 启动检测 - 发送 "start" 指令给后端
function startDetection() {
  if (detectionSocket?.readyState === WebSocket.OPEN) {
    detectionSocket.send('start');
  } else if (detectionSocket?.readyState === WebSocket.CONNECTING) {
    detectionSocket.addEventListener('open', startDetection, { once: true });
  }
}

function connectDetectionWebSocket() {
  if (!detectionWsUrl) return;
  try {
    detectionSocket = new WebSocket(detectionWsUrl);
    detectionSocket.onclose = () => {
      detectionRetry = window.setTimeout(connectDetectionWebSocket, 3000);
    };
  } catch (error) {
    console.error('建筑识别服务地址无效:', error);
  }
}

// 停止识别
async function closeDetect(){
  if (!detectionWsUrl) return;
  try {
    console.log("POST携带csrfToken:",csrfToken)
    const response = await axios.post('/api/close_status/', null, {
      headers: {
        'Content-Type': 'multipart/form-data',
        'X-CSRFToken': csrfToken
      },
      withCredentials: true,
      timeout: 60000 
    })

    alert('停止识别成功')
    console.log(response.data)
  } catch (error) {
    alert('停止建筑识别失败，请查看控制台日志')
    console.error(error)
  }
}
onMounted(() => {
  // 连接检测 WebSocket
  connectDetectionWebSocket();
  if (detectionWsUrl) fetchCsrfToken()
})
onBeforeUnmount(() => {
  window.clearTimeout(detectionRetry);
  if (detectionSocket) {
    detectionSocket.onclose = null;
    detectionSocket.close();
  }
});
</script>



<template>
  <BorderBox10 style="position: absolute; min-width: 500px; min-height: 300px; width: 500px; top: -4px; left: 325px; background-color: rgba(49, 68, 83, 0.8); overflow: hidden; z-index: 9;">
    <div class="dutyTitle">远程飞行</div>
    <div class="container">
      <!-- 左侧控制区 -->
      <div class="left-side">
        <div class="infoItem">
          <div class="infoName">失联动作</div>
          <el-select v-model="RCLostActionType" placeholder="请选择失联动作" size="small" style="width: 100%;">
            <el-option v-for="item in RCLostActionTypeOptions" :key="item.value" :label="item.label" :value="item.value" />
          </el-select>
        </div>

        <!-- 文件上传区域 -->
        <div class="file-upload-wrapper">
          <input
            ref="fileInput"
            type="file"
            accept="video/*"
            @change="handleFileChange"
            class="custom-file-input"
            style="display: none;"
          />
          <el-button
            type="primary"
            size="small"
            style="width: 100%; margin-top: 10px;"
            @click="$refs.fileInput.click()"
          >
            {{ selectedFile ? selectedFile.name : '选择视频文件' }}
          </el-button>
        </div>

        <!-- 按钮组 -->
        <div class="button-group">
          <!-- 一键起飞按钮 -->
          <!-- <el-button
            type="primary"
            style="flex: 1; margin-right: 4px; height: 40px;"
            @click="drcTakeOff"
          >
            <img src="../../../../../assets/icons/takeoff.png" alt="一键起飞" style="width: 20px; height: 20px; margin-right: 5px;">
            <span style="font-size: large; font-weight: bold;">一键起飞</span>
          </el-button> -->

          <!-- 开始推流按钮 -->
          <el-button
            type="success"
            style="flex: 1; margin-left: 4px; height: 40px;"
            @click="startPushStream"
            :disabled="!selectedFile || !detectionWsUrl"
          >
            <span style="font-size: large; font-weight: bold;">开始推流</span>
          </el-button>
        </div>
      </div>

      <!-- 右侧参数设置 -->
      <div class="right-side">
        <div class="infoItem">
          <div class="infoName">飞行作业高(ALT)(m)</div>
          <el-slider v-model="height" show-input :min="20" :max="120" size="small" style="width: 100%;" />
        </div>
        <div class="infoItem">
          <div class="infoName">返航高(ALT)(m)</div>
          <el-slider v-model="BackAltitude" show-input :min="20" :max="120" size="small" style="width: 100%;" />
        </div>
        <div class="infoItem">
          <div class="infoName">目标点高度(AGL)(m)</div>
          <el-slider v-model="PointAltitude" show-input :min="20" :max="120" size="small" style="width: 100%;" />
        </div>
      </div>
    </div>
  </BorderBox10>

  <BorderBox10 style="position: absolute; min-width: 500px; min-height: 300px; width: 500px; top: -4px; left: 325px; background-color: rgba(49, 68, 83, 0.8); overflow: hidden; z-index: 9;">
    <div class="dutyTitle">远程飞行</div>
    <div class="container">
      <!-- 左侧控制区 -->
      <div class="left-side">
        <div class="infoItem">
          <div class="infoName">失联动作</div>
          <el-select v-model="RCLostActionType" placeholder="请选择失联动作" size="small" style="width: 100%;">
            <el-option v-for="item in RCLostActionTypeOptions" :key="item.value" :label="item.label" :value="item.value" />
          </el-select>
        </div>

        <!-- 文件上传区域 -->
        <div class="file-upload-wrapper">
          <input
            ref="fileInput"
            type="file"
            accept="video/*"
            @change="handleFileChange"
            class="custom-file-input"
            style="display: none;"
          />
          <el-button
            type="primary"
            size="small"
            style="width: 100%; margin-top: 10px;"
            @click="$refs.fileInput.click()"
          >
            {{ selectedFile ? selectedFile.name : '选择视频文件' }}
          </el-button>
        </div>

   <!-- 按钮行：一键起飞（左） + 开始推流（右） -->
<div class="button-row">
  <!-- <el-button
    type="primary"
    style="height: 40px; width: 48%;"
    @click="drcTakeOff"
  >
    <img src="../../../../../assets/icons/takeoff.png" alt="一键起飞" style="width: 20px; height: 20px; margin-right: 5px;">
    <span style="font-size: large; font-weight: bold;" >一键起飞</span>
  </el-button> -->

  <el-button
    type="success"
    style="height: 40px; width: 48%;"
    @click="startPushStream"
    :disabled="!selectedFile || !detectionWsUrl"
  >
    <span style="font-size: large; font-weight: bold;">开始推流</span>
  </el-button>
  <!-- 关闭识别 -->
  <el-button
    type="success"
    style="height: 40px; width: 48%;"
    @click="closeDetect" :disabled="!detectionWsUrl"
  >
    <span style="font-size: large; font-weight: bold;">关闭识别</span>
  </el-button>
</div>
      </div>

      <!-- 右侧参数设置 -->
      <div class="right-side">
        <div class="infoItem">
          <div class="infoName">飞行作业高(ALT)(m)</div>
          <el-slider v-model="height" show-input :min="20" :max="120" size="small" style="width: 100%;" />
        </div>
        <div class="infoItem">
          <div class="infoName">返航高(ALT)(m)</div>
          <el-slider v-model="BackAltitude" show-input :min="20" :max="120" size="small" style="width: 100%;" />
        </div>
        <div class="infoItem">
          <div class="infoName">目标点高度(AGL)(m)</div>
          <el-slider v-model="PointAltitude" show-input :min="20" :max="120" size="small" style="width: 100%;" />
        </div>
      </div>
    </div>
  </BorderBox10>
</template>

<style scoped>

.dutyTitle {
  margin: 12px 0 8px;
  font-size: 20px;
  font-weight: bold;
  color: #ffffff;
  text-align: center;
}

.container {
  display: flex;
  gap: 8px;
  padding: 10px;
  height: 100%;
}

.left-side,
.right-side {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.infoItem {
  margin-bottom: 0;
  padding: 6px;
  border-radius: 6px;
  background-color: rgba(255, 255, 255, 0.05);
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
}

.infoName {
  font-size: 12px;
  color: #fff;
  margin-bottom: 4px;
  font-weight: bold;
}

.button-group {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 4px; /* 控制按钮之间的间距 */
}

.button-group .el-button {
  flex: 1;
  height: 40px;
  margin: 0;
  font-size: 14px;
  transition: all 0.15s ease;
}

.button-group .el-button:first-child {
  margin-right: 4px;
}

.button-group .el-button:last-child {
  margin-left: 4px;
}

.el-button:hover:not(:disabled) {
  transform: translateY(-1px);
  box-shadow: 0 1px 4px rgba(0, 0, 0, 0.15);
}

.el-button:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

/* 确保文字居中 */
.el-button span {
  vertical-align: middle;
}

.container > div {
  flex-shrink: 1;
}
.button-row {
  display: flex;
  justify-content: space-between; /* 关键：左右对齐 */
  align-items: center;
  gap: 4%; /* 可选：控制按钮间距 */
  margin-top: 4px;
}
</style>
