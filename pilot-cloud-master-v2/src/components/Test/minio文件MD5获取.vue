<template>
  <div class="control-panel">

    <!-- 🔥 推流按钮 -->
    <div class="live-control">
      <el-button type="success" size="large" @click="startLivePush">
        📹 开始直播
      </el-button>
      <el-button type="warning" size="large" @click="stopLivePush">
        ⏹️ 停止直播
      </el-button>
    </div>

    <!-- 状态提示 -->
    <div v-if="uploadStatus" class="status-text">
      状态: {{ uploadStatus }}
    </div>
  </div>
</template>

<script setup>

import MQTT from 'mqtt';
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
const client = MQTT.connect(
  `ws://${ipConfig.ip}:8083/mqtt`,
  MQTT_OPTIONS
);

// ==================== 🎯 推流控制逻辑（适配 thing/product/... 协议）====================

 // 你的网关 SN
const SRS_SERVER_IP = ipConfig.srsIp || '127.0.0.1'; // SRS 服务器 IP
const UID = 50000;
const TOKEN = import.meta.env.VITE_AGORA_TOKEN || '';
const CAMERA_INDEX = '39'; // 摄像头索引
const VIDEO_QUALITY = 0; // 0=低, 1=中, 2=高

// 生成唯一 tid
const generateTid = () => {
  return uuidv4();
};

// 👇 核心函数：开始推流
const startLivePush = () => {
  if (!client || !client.connected) {
    ElMessage.error('❌ MQTT 未连接，请检查网络');
    return;
  }

  // 1. 构造 channel 名称（如：1ZNDH1D0010098_39-0-7）
  const channel = `${GATEWAY_SN}_${CAMERA_INDEX}-0-7`;

  // 2. 构造 data.url 查询参数
  const urlParams = new URLSearchParams();
  urlParams.append('channel', channel);
  urlParams.append('sn', GATEWAY_SN);
  urlParams.append('token', TOKEN);
  urlParams.append('uid', UID.toString());

  // 3. 构造 video_id
  const videoId = `${GATEWAY_SN}/${CAMERA_INDEX}-0-7/normal-0`;

  // 4. 构造消息体
  const message = {
    "bid": bid.value,
    "tid": generateTid(),
    "timestamp": Date.now(),
    "method": 'live_start_push',
    "data": {
      "url": urlParams.toString(),     // 查询字符串
      "url_type": 0,                   // 0 = RTMP
      "video_id": videoId,
      "video_quality": VIDEO_QUALITY,
    },
  };

  // 5. 发送主题：thing/product/{gateway_sn}/services
  const requestTopic = `thing/product/${GATEWAY_SN}/services`;
  const replyTopic = `thing/product/${GATEWAY_SN}/services_reply`; // 监听响应

  // 6. 发布指令
  client.publish(requestTopic, JSON.stringify(message), { qos: 1 }, (err) => {
    if (err) {
      console.error('[MQTT] 发送失败:', err);
      ElMessage.error('发送指令失败');
      return;
    }
    console.log('[MQTT] 已发送 live_start_push 到:', requestTopic);
    uploadStatus.value = '等待设备响应...';
  });

  // 7. 监听设备响应（仅在本次请求期间）
  const handleReply = (topic, payload) => {
    try {
      const resp = JSON.parse(payload);
      console.log('[MQTT] 设备响应:', resp);

      if (resp.method === 'live_start_push' && resp.tid === message.tid) {
        if (resp.code === 0) {
          ElMessage.success('✅ 推流成功启动！');
          uploadStatus.value = '推流中...';
        } else {
          ElMessage.error(`❌ 推流失败: ${resp.msg || '未知错误'}`);
          uploadStatus.value = '推流失败';
        }
      }
    } catch (e) {
      console.error('解析响应失败:', e);
      ElMessage.error('设备响应格式错误');
    }
  };

  // 订阅回复主题（一次性订阅）
  client.subscribe(replyTopic, { qos: 1 }, (err) => {
    if (err) {
      console.error('[MQTT] 订阅回复主题失败:', err);
      return;
    }
    console.log('🟢 已订阅回复主题:', replyTopic);
  });

  // 监听回复（只处理一次）
  client.on('message', (t, p) => {
    if (t === replyTopic) {
      handleReply(t, p);
      // 只处理一次，避免重复触发
      client.unsubscribe(replyTopic, () => {
        console.log('🗑️ 已取消订阅回复主题');
      });
    }
  });
};

// 👇 可选：停止推流（同理）
const stopLivePush = () => {
  if (!client || !client.connected) {
    ElMessage.error('MQTT 未连接');
    return;
  }

  const message = {
    bid: bid.value,
    tid: generateTid(),
    timestamp: Date.now(),
    method: 'live_stop_push',
    data: {
      video_id: `${GATEWAY_SN}/${CAMERA_INDEX}-0-7/normal-0`,
    },
  };

  const topic = `thing/product/${GATEWAY_SN}/services`;

  client.publish(topic, JSON.stringify(message), { qos: 1 }, (err) => {
    if (err) {
      ElMessage.error('停止指令发送失败');
    } else {
      ElMessage.info('已发送停止推流指令');
    }
  });
};
</script>