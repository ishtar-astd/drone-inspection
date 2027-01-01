<script setup>
import { onMounted, onUnmounted, ref } from 'vue';
import MQTT from 'mqtt';
import { ipConfig, SN } from '@/types/ip_sn';
import { uuidv4 } from '@/utils/uuid';

// MQTT 配置（严格对齐 Topic 方向）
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

// 核心变量（严格 UUID 格式）
const bid = ref(uuidv4()); // 业务链路唯一标识
const flight_id = ref(uuidv4()); // 任务唯一标识
let baseTid = uuidv4(); // 基础 TID 派生请求 ID
let timestamp = Date.now();

// MQTT 客户端（区分上行/下行主题）
const GATEWAY_SN = SN.DOCK2_gateway;
const client = MQTT.connect(
  `ws://${ipConfig.ip}:8083/mqtt`, 
  MQTT_OPTIONS
);

// 发送任务准备（上行：客户端→机场）
const sendTaskPrepare = () => {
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
      err 
        ? console.error("[任务准备失败]", err) 
        : console.log("[任务准备发送]", payload);
    }
  );
};

// 发送任务执行（上行：客户端→机场）
const sendTaskExecute = () => {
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
      err 
        ? console.error("[任务执行失败]", err) 
        : console.log("[任务执行发送]", payload);
  });

  client.publish(
    `thing/product/${GATEWAY_SN}/services`,
    JSON.stringify(payload),
    { "qos": 1 },
    (err) => {
      err 
        ? console.error("[任务执行失败]", err) 
        : console.log("[任务执行发送]", payload);
    }
  );
};

// 发送资源获取响应（下行：客户端→机场）
const sendTaskResourceReply = (originalMsg) => {
  const { tid: originalTid, bid: originalBid, timestamp: originalTimestamp} = originalMsg;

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
    "timestamp": originalTimestamp,
    "method": "flighttask_resource_get"
  };

  client.publish(
    `thing/product/${GATEWAY_SN}/requests_reply`,
    JSON.stringify(payload),
    { "qos": 1 },
    (err) => {
      err 
        ? console.error("[资源响应失败]", err) 
        : console.log("[资源响应发送]", payload);
    }
  );
};

// 心跳发送（上行：客户端→机场）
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
      err 
        ? console.error("[心跳失败]", err) 
        : console.log("[心跳发送]", payload);
    }
  );
};

// 回复任务就绪（下行：客户端→机场）
const replyFlightTaskReady = (tid) => {
  const payload = {
    "bid": uuidv4(),
    "tid": tid,
    "method": "flighttask_ready",
    "timestamp": Date.now(),
    "data": { "result": 0 },
  };

  client.publish(
    `thing/product/${GATEWAY_SN}/events_reply`,
    JSON.stringify(payload),
    { "qos": 1 },
    (err) => {
      err 
        ? console.error("[就绪回复失败]", err) 
        : console.log("[就绪回复发送]", payload);
    }
  );
};

// 消息监听（区分上行/下行）
client.on('message', (topic, message) => {
  const msg = JSON.parse(message.toString());
  console.log('[收到消息]', topic, msg);

  // 1. 任务准备响应（下行：机场→客户端）
  if (topic.endsWith('services_reply') && msg["method"] === 'flighttask_prepare') {
    msg["data"]?.["result"] === 0 
      ? console.log("[任务准备成功] 等待就绪通知...") 
      : console.error("[任务准备失败]", msg["data"]?.["error_code"]);
  }

  // 2. 任务就绪通知（上行：机场→客户端）
  if (topic.endsWith('events') && msg["method"] === 'flighttask_ready') {
    console.log("[任务就绪通知] 回复机场...");
    replyFlightTaskReady(msg["tid"]);
  }

  // 3. 资源获取请求（上行：机场→客户端）
  if (topic.endsWith('requests') && msg["method"] === 'flighttask_resource_get') {
    console.log("[资源获取请求] 机场需要航线文件，准备响应...");
    sendTaskResourceReply(msg);
  }

  // 4. 任务执行响应（下行：机场→客户端）
  if (topic.endsWith('services_reply') && msg["method"] === 'flighttask_execute') {
    msg["data"]?.["result"] === 0 
      ? console.log("[任务执行成功] 开始执行...") 
      : console.error("[任务执行失败]", msg["data"]?.["error_code"]);
  }

  // 5. 心跳响应（下行：机场→客户端）
  if (topic.endsWith('drc/up') && msg["method"] === 'heart_beat') {
    console.log("[心跳响应] 正常");
  }

  // 新增：处理 airsense_warning 并回复
  if (topic.endsWith('events') && msg.method === 'airsense_warning' && msg.need_reply === 1) {
    console.log("[收到空域警告] 准备回复...");
    const replyMsg = {
      "bid": msg.bid, // 复用原消息的 bid
      "tid": msg.tid, // 复用原消息的 tid
      "method": "airsense_warning",
      "timestamp": Date.now(),
      "data": { "result": 0 } // 0 表示已收到警告
    };
    client.publish(
      `thing/product/${GATEWAY_SN}/events_reply`,
      JSON.stringify(replyMsg),
      { qos: 1 },
      (err) => {
        err ? console.error("[空域警告回复失败]", err)
            : console.log("[空域警告回复成功]", replyMsg);
      }
    );
  }

});

// MQTT 连接管理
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
      err 
        ? console.error(`[订阅失败] ${topic}`, err) 
        : console.log(`[订阅成功] ${topic}`);
    });
  });
});

client.on('reconnect', () => console.log("[MQTT 重连中]"));
client.on('error', (err) => console.error("[MQTT 错误]", err));
client.on('close', () => console.error("[MQTT 已断开]"));

// 组件生命周期
onMounted(() => {
  setInterval(sendHeartbeat, 20000);
});

onUnmounted(() => {
  client.end();
  console.log("[MQTT 已销毁]");
});
</script>

<template>
  <div class="infoItem">
    <el-button type="primary" @click="sendTaskPrepare">
      下发任务（services → flighttask_prepare）
    </el-button>
    <el-button type="primary" @click="sendTaskExecute">
      执行任务（services → flighttask_execute）
    </el-button>
    <el-button type="primary" disabled>
      心跳检测中（drc/down → heart_beat）
    </el-button>
  </div>
</template>

<style scoped>
.infoItem {
  border-radius: 6px;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
  padding: 10px;
  margin: 10px 0;
}
</style>