<script setup>
import { onMounted, onUnmounted } from 'vue';
import MQTT from 'mqtt';
import { ipConfig, SN } from '@/types/ip_sn';
import { uuidv4 } from '@/utils/uuid';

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
const bid = uuidv4();
const tid = uuidv4();
const flight_id = uuidv4();
const timestamp = new Date().getTime();

// 创建 MQTT 客户端实例
const client = MQTT.connect(`ws://${ipConfig.ip}:8083/mqtt`, options);

const gatewaySN = SN.DOCK2_gateway;

// 定义心跳间隔（单位：毫秒）
const heartbeatInterval = 5000;

// 发送任务下发指令
const sendTaskPrepare = () => {
  const taskPrepareMessage = {
    "bid": bid,
    "data": {
      "break_point": {
        "index": 1,
        "progress": 0.34,
        "state": 0,
        "wayline_id": 0
      },
      "executable_conditions": {
        "storage_capacity": 100
      },
      "execute_time": timestamp + 6000,
      "exit_wayline_when_rc_lost": 0,
      "file": {
        "fingerprint": "cc0b9e06b745caa43df960130a0d00ac",
        "url": "http://127.0.0.1:9001/browser/cloud/wayline%2Fwaylines.wpml" 
      },
      "flight_id": flight_id,
      "flight_safety_advance_check": 1,
      "out_of_control_action": 0,
      "ready_conditions": {
        "battery_capacity": 90,
        "begin_time": timestamp + 6000,
        "end_time": timestamp + 600000,
      },
      "rth_altitude": 100,
      "simulate_mission": {
        "is_enable": 1,
        "latitude": 28.914304,
        "longitude": 115.824111
      },
      "task_type": 2,
      "wayline_precision_type": 0
    },
    "tid": tid,
    "timestamp": timestamp,
    "method": "flighttask_prepare"
  };
  client.publish(
    `thing/product/${gatewaySN}/services`,
    JSON.stringify(taskPrepareMessage),
    { qos: 0 },
    (err) => {
      if (err) {
        console.error("任务下发请求发送失败", err);
      } else {
        console.log("任务下发请求发送成功", taskPrepareMessage);
      }
    }
  );
};

// 发送任务执行指令
const sendTaskExecute = () => {
  const taskExecuteMessage = {
    "bid": bid,
    "data": {
      "flight_id": flight_id,
      "multi_dock_task": {
        "dock_infos": [
          {
            "alternate_land_point": {
              "height": 0,
              "is_configured": 1,
              "latitude": 28.914304,
              "longitude": 115.824111,
              "safe_land_height": 30
            },
            "dock_type": "takeoff",
            "heading": -78.7066650390625,
            "height": 30.81130027770996,
            "home_position_is_valid": 1,
            "index": 1,
            "latitude": 28.914304,
            "longitude": 115.824111,
            "rtcm_info": {
              "host": "120.253.226.97",
              "mount_point": "RTCM33_GRCEJ",
              "port": "8002",
              "rtcm_device_type": 1,
              "source_type": 3
            },
            "sn": "7CTDM5900B3X1B"
          },
          {
            "alternate_land_point": {
              "height": 0,
              "is_configured": 1,
              "latitude": 28.914304,
              "longitude": 115.824111,
              "safe_land_height": 30
            },
            "dock_type": "landing",
            "heading": -69.79183197021484,
            "height": 32.31420135498047,
            "home_position_is_valid": 1,
            "index": 2,
            "latitude": 28.914304,
            "longitude": 115.824111,
            "rtcm_info": {
              "host": "120.253.226.97",
              "mount_point": "RTCM33_GRCEJ",
              "port": "8002",
              "rtcm_device_type": 1,
              "source_type": 3
            },
            "sn": "7CTDM5900BK07M"
          }
        ],
        "wireless_link_topo": {
          "center_node": {
            "sdr_id": 933765657,
            "sn": "1581F6Q8D245P00EKS87"
          },
          "leaf_nodes": [
            {
              "control_source_index": 1,
              "sdr_id": 920128532,
              "sn": "7CTDM5900B3X1B"
            },
            {
              "control_source_index": 2,
              "sdr_id": 911741468,
              "sn": "7CTDM5900BK07M"
            }
          ],
          "secret_code": [
          0,0,0,0,1,0,0,0,184,104,154,156,54,216,112,105,167,66,240,207,24,227,227,6,124,28,161,71]
        }
      }
    },
    "method": "flighttask_execute",
    "tid": tid,
    "timestamp": timestamp
  };
  client.publish(
    `thing/product/${gatewaySN}/services`,
    JSON.stringify(taskExecuteMessage),
    { qos: 0 },
    (err) => {
      if (err) {
        console.error("任务执行请求发送失败", err);
      } else {
        console.log("任务执行请求发送成功", taskExecuteMessage);
      }
    }
  );
};

// 定时发送心跳请求
const sendHeartbeat = () => {
  const heartbeatMessage = {
    data: {
      timestamp: timestamp,
    },
    method: "heart_beat",
    seq: 1
  };
  client.publish(
    `thing/product/${gatewaySN}/drc/down`,
    JSON.stringify(heartbeatMessage),
    { qos: 0 },
    (err) => {
      if (err) {
        console.error("心跳请求发送失败", err);
      } else {
        console.log("心跳请求发送成功", heartbeatMessage);
      }
    }
  );
};

// 监听所有消息
client.on('message', (topic, message) => {
  console.log('收到消息:', topic, message.toString());
  const msg = JSON.parse(message.toString());

  if (topic === `thing/product/+/drc/up` && msg.method === "heart_beat") {
    console.log("收到心跳响应:", msg);
  }

  // 处理 DRC 链路状态通知
  if (msg.method === "drc_status_notify") {
    console.log("收到 DRC 链路状态通知:", msg);
    const drcState = msg.data.drc_state;
    const result = msg.data.result;
    const stateMap = {
      0: "未连接",
      1: "连接中",
      2: "已连接"
    };
    console.log(`DRC 链路状态: ${stateMap[drcState]}, 返回码: ${result}`);
  }

  // 处理 DRC 飞行控制无效原因通知
  if (msg.method === "joystick_invalid_notify") {
    console.log("收到 DRC 飞行控制无效原因通知:", msg);
}
});
// MQTT 连接成功的处理
client.on('connect', () => {
console.log("MQTT 连接成功");
// 订阅心跳响应主题
client.subscribe(`thing/product/${gatewaySN}/drc/up`, (err) => {
if (err) {
console.error("心跳响应主题订阅失败", err);
} else {
console.log("心跳响应主题订阅成功");
}
});
});
// MQTT 重连的处理
client.on('reconnect', () => {
console.log('MQTT 重连');
});
// MQTT 错误的处理
client.on('error', (err) => {
console.error('MQTT 错误:', err);
});
// 组件挂载时启动心跳检测和任务下发
onMounted(() => {
// 定时发送心跳请求
setInterval(sendHeartbeat, heartbeatInterval);
// 发送任务下发指令
sendTaskPrepare();
// 发送任务执行指令
sendTaskExecute();
});
// 组件卸载时断开 MQTT 连接
onUnmounted(() => {
client.end();
});
</script>
<template> <div class="infoItem"> <el-button type="primary" style="width: 240px;" @click="sendTaskPrepare">下发任务</el-button> <el-button type="primary" style="width: 240px;" @click="sendTaskExecute">执行任务</el-button> <el-button type="primary" style="width: 240px;">心跳检测已启动</el-button> </div> </template><style scoped> .infoItem { border-radius: 6px; box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1); flex: 1; min-width: 50px; text-align: left; } </style>