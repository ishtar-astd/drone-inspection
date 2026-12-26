<template>
  <div>
    <div class="infoItem">
      <el-button @click="drcTakeOff">一键起飞</el-button>
      <el-button @click="goHome">一键返航</el-button>
    </div>
    <div class="infoItem">
      <el-button @click="simOn">开启sim</el-button>
      <el-button @click="esimActivate">esim激活</el-button>
      <el-button @click="simSlotSwitch">esim/sim</el-button>
    </div>
    <div class="infoItem">
      <el-button @click="TargetPoint(flyToCommand1)">第一个点</el-button>
      <el-button @click="TargetPoint(flyToCommand2)">第二个点</el-button>
      <el-button @click="TargetPoint(flyToCommand3)">第三个点</el-button>
      <el-button @click="newPoint(flyToCommandNew1)">更新航点1</el-button>
      <el-button @click="newPoint(flyToCommandNew2)">更新航点2</el-button>
      <el-button @click="stopFlyToCommandEnd">结束目标点飞行(急停)</el-button>
    </div>
    <div class="infoItem">
      <el-button @click="nextTargetPoint">模拟自动执行航线航点</el-button>
    </div>
    <div class="infoItem">
      <el-button type="primary" style="width: 240px;" @click="sendTaskPrepare">下发任务</el-button>
      <el-button type="primary" style="width: 240px;" @click="uploadFlighttaskMediaPrioritize">调整文件最高优先级</el-button>
      <el-button type="primary" style="width: 240px;" @click="sendTaskExecute">执行任务</el-button>
    </div>
    <div>
      <form id="form">
        <label for="submitFile">
          <div class="lBut"><span>加载航线并执行</span></div>
        </label>
        <input id="submitFile" type="file" style="display: none" @change="handleFileChange" />
      </form>
    </div>
  </div>
</template>

<script setup>
import MQTT from 'mqtt';
import { uuidv4 } from '@/utils/uuid';
import { ipConfig, SN } from '@/types/ip_sn';
import {  onMounted, ref } from 'vue';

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
const fly_to_id = uuidv4();
const tid = uuidv4();
const flight_id = uuidv4();
const timestamp = () => new Date().getTime(); // 动态获取时间戳
console.log('当前时间戳:', timestamp);
const gatewaySN = SN.DOCK2_gateway;

let jsonData = ref([]);
let flyPoints = ref([]);


// 文件修改方法
function handleFileChange(event) {
  const file = event.target.files[0];
  if (file.name.endsWith('.txt') || file.type.match('text/plain')) {
    const reader = new FileReader();
    reader.onload = (e) => {
      try {
        jsonData.value = JSON.parse(e.target.result);
        flyPoints.value = jsonData.value.waypoints.map(item => {
          return {
            latitude: item.coordinates[0],
            longitude: item.coordinates[1],
          
          };
        });
        targetCoordinate = flyPoints.value.map(item => {
          return [item.longitude, item.latitude];
        });
        console.log('转换后的数据:', targetCoordinate);
        nextTargetPoint();
      } catch (error) {
        console.error('解析 JSON 时出错:', error);
      }
    };
    reader.readAsText(file);
  }
}
// 调整文件优先级
const uploadFlighttaskMediaPrioritize = () => {
  const uploadMessage = {
     "bid": bid,
      "data": {
        "flight_id": flight_id,
      },
      "tid": tid,
      "timestamp": timestamp,
      "method": "upload_flighttask_media_prioritize"
    }
  client.publish(
    `thing/product/${gatewaySN}/services`,
    JSON.stringify(uploadMessage),
    { qos: 0 },
    (err) => {
      if (err) {
        console.error("调整文件优先级请求发送失败", err);
      } else {
        console.log("调整文件优先级请求发送成功", uploadMessage);
      }
    }
  );
}
// 发送任务下发指令
const sendTaskPrepare = () => {
  const taskPrepareMessage = {
    "bid": bid,
    "data": {
      "executable_conditions": {
        "storage_capacity": 70
      },
      "execute_time": timestamp(),
      "file": {
        "fingerprint": "328520698b284cd6e2c9cec3f0f38fb7",
        "url": "http://127.0.0.1:9000/cloud/wayline/fly.kmz"
      },
      "flight_id": "1025",
      "flight_safety_advance_check": 0,
      "out_of_control_action": 0,
      "exit_wayline_when_rc_lost":1,
      "wayline_precision_type":0,
      "rth_altitude": 70,
      "rth_mode": 1,
      "simulate_mission": {
        "is_enable": 1,
        "latitude": 28.914304,
        "longitude": 115.824111
      },
      "task_type": 0
    },
    "tid": tid,
    "timestamp": timestamp(),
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
      "flight_id": "1025",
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
              "safe_land_height": 20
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
const simOn = () => {
  const simMessage = {
    "data":{
      "link_workmode":1,
    },
    "method": "sdr_workmode_switch"
  }
  client.publish(
    `thing/product/${gatewaySN}/services`,
    JSON.stringify(simMessage),
    { qos: 0 },
    (err) => {
      if (err) {
        console.error("开启增强图传开关失败", err);
      } else {
        console.log("开启增强图传开关成功", simMessage);
      }
    }
  );
};
const esimActivate = () => {
  const esimActivateMessage = {
    "bid": bid,
    "data": {
      "imei": (import.meta.env.VITE_DEVICE_IMEI || ''), 
      "device_type": "dock" 
    },
    "method": "esim_activate"
  };
  client.publish(
    `thing/product/${gatewaySN}/services`,
    JSON.stringify(esimActivateMessage),
    { qos: 0 },
    (err) => {
      if (err) {
        console.error("eSIM 激活请求发送失败", err);
      } else {
        console.log("eSIM 激活请求发送成功", esimActivateMessage);
      }
    }
  );
};
// eSIM 和 SIM 切换
const simSlotSwitch = () => {
  const simSlotSwitchMessage = {
    "bid": bid,
    "data": {
      "imei": "863285066647077", // 示例 IMEI，实际需要替换为真实值
      "device_type": "dock", // "dock" 或 "drone"
      "sim_slot": 1 // 1: 实体 SIM 卡, 2: eSIM
    },
    "method": "sim_slot_switch"
  };
  client.publish(
    `thing/product/${gatewaySN}/services`,
    JSON.stringify(simSlotSwitchMessage),
    { qos: 0 },
    (err) => {
      if (err) {
        console.error("eSIM 和 SIM 切换请求发送失败", err);
      } else {
        console.log("eSIM 和 SIM 切换请求发送成功", simSlotSwitchMessage);
      }
    }
  );
};
// 一键起飞命令
const takeoffCommand = {
  "bid": bid,
  "data": {
    "commander_flight_height": 20, // 全局生效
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
const drcTakeOff = () => {
  const topic = `thing/product/${gatewaySN}/services`;
  console.log('takeoffCommand', takeoffCommand);
  client.publish(topic, JSON.stringify(takeoffCommand), { qos: 0 }, (err) => {
    if (err) {
      console.error('一键起飞失败', err);
    } else {
      console.log('一键起飞成功');
      // 起飞后开始目标点飞行
      // nextTargetPoint();
    }
  });
};

// 一键返航
const goHome = () => {
  const goHomeMessage = {
    "data": {},
    "method": "return_home"
  }
  client.publish(
    `thing/product/${gatewaySN}/services`,
    JSON.stringify(goHomeMessage),
    { qos: 0 },
    (err) => {
      if (err) {
        console.error("一键返航请求发送失败", err);
      } else {
        console.log("一键返航请求发送成功", goHomeMessage);
      }
    }
  );
}


// 定时发送心跳请求let seq = 1;
let seq = 1;
// 心跳请求数据模板
const drcHeartbeat = () => ({
  data: {
    timestamp: timestamp(),
  },
  method: "heart_beat",
  seq: seq++
});
const sendHeartbeat = () => {
  const heartbeatMessage = drcHeartbeat();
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

  
// 目标点数组
var targetCoordinate = [
  [115.81883471843896,28.71772539941959],
  [115.81946332644402,28.717664618274235],
  [115.8194092192731,28.717272764208648],
];

const flyToCommand1 = {
  "bid": bid,
  "data": {
    "fly_to_id": fly_to_id,
    "max_speed": 12,
    "points": [
      {
        "height": 50,
        "latitude": 28.71772539941959,
        "longitude": 115.81883471843896
      }
    ]
  },
  "tid": tid,
  "timestamp": timestamp(),
  "method": "fly_to_point"
};
const flyToCommand2 = {
  "bid": bid,
  "data": {
    "fly_to_id": fly_to_id,
    "max_speed": 12,
    "points": [
      {
        "height": 50,
        "latitude": 28.717664618274235,
        "longitude": 115.81946332644402
      }
    ]
  },
  "tid": tid,
  "timestamp": timestamp(),
  "method": "fly_to_point"
};

const flyToCommand3 = {
"bid": bid,
	"data": {
    "fly_to_id": fly_to_id,
		"max_speed": 12,
		"points": [
			{
			  "height": 50,
        "latitude": 28.717272764208648,
        "longitude": 115.8194092192731
			}
		]
	},
	"tid": tid,
	"timestamp": timestamp(),
  "method": "fly_to_point"
};

const flyToCommandNew1 = {
"bid": bid,
	"data": {
		"max_speed": 12,
		"points": [
			{
			  "height": 50,
        "latitude": 28.717664618274235,
        "longitude": 115.81946332644402
			}
		]
	},
	"tid": tid,
	"timestamp": timestamp(),
  "method": "fly_to_point"
};
const flyToCommandNew2 = {
"bid": bid,
	"data": {
		"max_speed": 12,
		"points": [
			{
			  "height": 50,
        "latitude": 28.71772539941959,
        "longitude": 115.81883471843896
			}
		]
	},
	"tid": tid,
	"timestamp": timestamp(),
  "method": "fly_to_point"
};
// 更新flyto 
const newPoint = (newCommand) => {
  client.publish(`thing/product/${gatewaySN}/services`, JSON.stringify(newCommand), { qos: 0 }, (err) => {
    if (err) {
      console.log("消息发布失败", err);
    } else {
      console.log("发送目标点飞行命令", flyToCommand3);
    }
  });
};
// 结束目标点飞行
const flyToCommandEnd = {
	"bid": bid,
	"data": {},
	"tid": tid,
	"timestamp": timestamp(),
	"method": "fly_to_point_stop"

};
const stopFlyToCommandEnd = () => {
  client.publish(`thing/product/${gatewaySN}/services`, JSON.stringify(flyToCommandEnd), { qos: 0 }, (err) => {
    if (err) {
      console.log("结束目标点飞行失败", err);
    } else {
      console.log("发送结束目标点飞行命令", flyToCommandEnd);
    }
  });
};
// 目标点飞行
const TargetPoint = (flyToCommand) => {
    // 下发飞行命令
    client.publish(`thing/product/${gatewaySN}/services`, JSON.stringify(flyToCommand), { qos: 0 }, (err) => {
      if (err) {
        console.log("消息发布失败", err);
      } else {
        console.log("发送目标点飞行命令", flyToCommand);
      }
    });
};


// 当前飞行点坐标
let flyPointCoordinate = {
  latitude: 28.717515202371395,
  longitude: 115.81919164512811,
};

// OSD 实时坐标
let osdCoordinate = ref({
  latitude: flyPointCoordinate.latitude,
  longitude: flyPointCoordinate.longitude,
})

// 当前目标点索引
let currentTargetIndex = 0;

// 目标点飞行命令
const flyToCommand = {
  "bid": bid,
  "data": {
    "fly_to_id": fly_to_id,
    "max_speed": 5,
    "points": [
      {
        "height": 50,
        "latitude": flyPointCoordinate.latitude,
        "longitude": flyPointCoordinate.longitude
      }
    ]
  },
  "tid": tid,
  "timestamp": timestamp(),
  "method": "fly_to_point"
};



// 下一个目标点
const nextTargetPoint = () => {
  if (currentTargetIndex < targetCoordinate.length) {
    // 更新目标点坐标
    flyPointCoordinate.latitude = targetCoordinate[currentTargetIndex][1];
    flyPointCoordinate.longitude = targetCoordinate[currentTargetIndex][0];
    // 更新飞行命令
    flyToCommand.data.points[0].latitude = flyPointCoordinate.latitude;
    flyToCommand.data.points[0].longitude = flyPointCoordinate.longitude;
    flyToCommand.timestamp = timestamp();
    // 下发飞行命令
    client.publish(`thing/product/${gatewaySN}/services`, JSON.stringify(flyToCommand), { qos: 0 }, (err) => {
      if (err) {
        console.log("消息发布失败", err);
      } else {
        console.log("发送目标点飞行命令", flyToCommand);
      }
    });
  } else {
    console.log("所有目标点飞行完成");
  }
};


// 检查是否到达目标点
const checkTargetReached = () => {
  const distance = calculateDistance(
    osdCoordinate.value.latitude,
    osdCoordinate.value.longitude,
    flyPointCoordinate.latitude,
    flyPointCoordinate.longitude
  );
  console.log("距离目标点距离：", distance);
  if (distance < 1) { // 小于1米
    console.log("到达目标点，切换到下一个目标点");
    currentTargetIndex++;
    nextTargetPoint();
  }
};

// 计算两点之间的距离（经纬度转换为距离）
const calculateDistance = (lat1, lon1, lat2, lon2) => {
  const R = 6371e3; // 地球半径，单位：米
  const phi1 = lat1 * Math.PI / 180;
  const phi2 = lat2 * Math.PI / 180;
  const deltaPhi = (lat2 - lat1) * Math.PI / 180;
  const deltaLambda = (lon2 - lon1) * Math.PI / 180;

  const a = Math.sin(deltaPhi / 2) * Math.sin(deltaPhi / 2) +
            Math.cos(phi1) * Math.cos(phi2) *
            Math.sin(deltaLambda / 2) * Math.sin(deltaLambda / 2);
  const c = 2 * Math.atan2(Math.sqrt(a), Math.sqrt(1 - a));

  return R * c; // 返回距离，单位：米
};


// 订阅事件主题
const subscribeEvents = () => {
  const eventTopic = `thing/product/${gatewaySN}/events`;
  const osdTopic = `thing/product/${SN.DOCK2_device}/osd`; 
  const servicesReplyTopic = `thing/product/${SN.DOCK2_device}/services_reply`; 
  const requestsTopic = `thing/product/${SN.DOCK2_device}/requests`;

  // 订阅请求主题
  client.subscribe(requestsTopic, (err) => {
    if (err) {
      console.error("订阅请求主题失败", err);
    } else {
      console.log("成功订阅请求主题", requestsTopic);
    }
  });

  // 订阅事件主题
  client.subscribe(eventTopic, (err) => {
    if (err) {
      console.error("订阅事件主题失败", err);
    } else {
      console.log("成功订阅事件主题", eventTopic);
    }
  });

  // 订阅事件回复主题
  client.subscribe(servicesReplyTopic, (err) => {
    if (err) {
      console.error("订阅事件回复主题失败", err);
    } else {
      console.log("成功订阅事件回复主题", servicesReplyTopic);
    }
  });

  // 订阅OSD主题
  client.subscribe(osdTopic, (err) => {
    if (err) {
      console.error("订阅OSD主题失败", err);
    } else {
      console.log("成功订阅OSD主题", osdTopic);
    }
  });

  // 监听消息
  client.on("message", (topic, message) => {
    const msg = JSON.parse(message.toString());

    // 处理 flighttask_resource_get 请求
    if (topic === requestsTopic && msg.method === "flighttask_resource_get") {
      handleFlighttaskResourceGet(msg);
    }

    // 检查code状态
    if (topic === eventTopic && msg.method === "hms") {
      if (msg.data && msg.data.list) {
        msg.data.list.forEach((item) => {
          if (item.level === 2) {
            console.log(`错误码: ${item.code}`);
          }
        });
      }
    }

    // 检查是否为状态更新消息
    if (topic === osdTopic && msg.data) {
      // 提取 height, latitude, longitude
      const height = msg.data.height;
      const latitude = msg.data.latitude;
      const longitude = msg.data.longitude;

      if (height !== undefined && latitude !== undefined && longitude !== undefined) {
        console.log(`高度: ${height} 米`);
        console.log(`纬度: ${latitude}`);
        console.log(`经度: ${longitude}`);
      }
    }

    if (topic === osdTopic) {
      // 更新 OSD 实时坐标
      if (msg.latitude && msg.longitude) {
        osdCoordinate.value.latitude = msg.latitude;
        osdCoordinate.value.longitude = msg.longitude;
        // 检查是否到达目标点
        checkTargetReached();
      }
    }

    if (topic === servicesReplyTopic) {
      console.log("service_reply:", msg);
    }
  });
};

// 处理 flighttask_resource_get 请求
const handleFlighttaskResourceGet = (request) => {
  const { bid, tid, data } = request;
  const { flight_id } = data;

  console.log(`收到 flighttask_resource_get 请求，flight_id: ${flight_id}`);

  // 构造回复消息
  const replyMessage = {
    bid: bid, 
    data: {
      output: {
        "file": {
          "fingerprint": "328520698b284cd6e2c9cec3f0f38fb7",
          "url": "http://127.0.0.1:9000/cloud/wayline/fly.kmz"
        },
      },
      result: 0 
    },
    tid: tid, 
    timestamp: timestamp(), 
    method: "flighttask_resource_get"
  };

  // 发布回复消息
  client.publish(
    `thing/product/${gatewaySN}/requests_reply`,
    JSON.stringify(replyMessage),
    { qos: 0 },
    (err) => {
      if (err) {
        console.error("任务资源获取回复发送失败", err);
      } else {
        console.log("任务资源获取回复发送成功", replyMessage);
      }
    }
  );
};
// 初始化订阅
onMounted(()=>{
  sendHeartbeat();
  subscribeEvents();
  setInterval(() => {
    sendHeartbeat();
  }, 60000);
})
</script>
<style scoped>
.lBut{
	width: 115px;
	height: 32px;
	font-size: 15px;
	line-height: 1.15;
	display: flex;
	justify-content: center;
	align-items: center;
	border-radius: 4px;
	padding: 8px 10px;
	transition: all 0.5s;
	white-space: nowrap;
	background-color: #409eff;
	color: white;
	border: 1px solid #409eff;
}
</style>