<template>
  <div>
    <div class="infoItem">
      <el-button @click="drcTakeOff">一键起飞</el-button>
      <el-button @click="goHome">一键返航</el-button>
    </div>
    <div class="infoItem">
      <el-button @click="stopFlyToCommandEnd">结束目标点飞行(急停)</el-button>
      <el-button @click="TargetPoint(flyToCommand1)">第一个点</el-button>
      <el-button @click="TargetPoint(flyToCommand2)">第二个点</el-button>
      <el-button @click="TargetPoint(flyToCommand3)">第三个点</el-button>
      <el-button @click="nextTargetPoint">下一目标点</el-button>
    </div>
    <div class="infoItem">
      <el-button @click="nextTargetPoint">模拟自动执行航线航点</el-button>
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
import { onMounted, ref, watch } from 'vue';
import useLineStore from '@/store/editOrOnduty/line';
const lineStore = useLineStore();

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
const timestamp = () => new Date().getTime(); // 动态获取时间戳
const gatewaySN = SN.DOCK2_gateway;
// 目标点数组
var targetCoordinate = [
  // [115.81934375301512,28.717630935233093],
  // [115.81887491620395,28.717652992422376],
  // [115.81933307510965,28.7174676231296],
  [115.81887080664865,28.717773436787652],
  [115.8194011978631,28.717284741574066],
  [115.81942221627723,28.71773149876435]
];

watch(() => lineStore.dockPoints, (newValue) => {
   if (newValue.length > 0) {
     targetCoordinate = newValue.map(item => [item.longitude, item.latitude]);
     console.log('更新后的目标点坐标:', targetCoordinate);
   }
 }, { immediate: true });
let jsonData = ref([]);
let flyPoints = ref([]);
// 当前目标点索引
let currentTargetIndex = ref(0);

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
        lineStore.dockPoints = targetCoordinate;
        console.log('转换后的数据:', targetCoordinate);
      } catch (error) {
        console.error('解析 JSON 时出错:', error);
      }
    };
    reader.readAsText(file);
  }
}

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
    "rth_altitude": 77, // 返航高度
    "security_takeoff_height": 50,
    "target_height": 50, // 目标点高度
    "target_latitude": 28.717515202371395, // 目标点纬度
    "target_longitude": 115.81919164512811, // 目标点经度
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
      // currentTargetIndex++;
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
const flyToCommand1 = {
  "bid": bid,
  "data": {
    "fly_to_id": fly_to_id,
    "max_speed": 12,
    "points": [
      {
        "height": 50,
        "latitude": targetCoordinate[0][1],
        "longitude": targetCoordinate[0][0]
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
        "latitude": targetCoordinate[1][1],
        "longitude": targetCoordinate[1][0]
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
        "latitude": targetCoordinate[2][1],
        "longitude": targetCoordinate[2][0]
            }
        ]
    },
    "tid": tid,
    "timestamp": timestamp(),
  "method": "fly_to_point"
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
// // 目标点数组
// var targetCoordinate = [
//   // [115.81934375301512,28.717630935233093],
//   // [115.81887491620395,28.717652992422376],
//   // [115.81933307510965,28.7174676231296],
//   [115.81887080664865,28.717773436787652],
//   [115.8194011978631,28.717284741574066],
//   [115.81942221627723,28.71773149876435]
// ];
function vincentyFormula(lat1, lon1, lat2, lon2) {
  // 地球椭球体参数
  const a = 6378137.0; // 赤道半径
  const f = 1 / 298.257223563; // 扁率
  const b = (1 - f) * a;

  // 将经纬度转换为弧度
  const toRadians = (degrees) => degrees * Math.PI / 180;
  lat1 = toRadians(lat1);
  lon1 = toRadians(lon1);
  lat2 = toRadians(lat2);
  lon2 = toRadians(lon2);

  // 计算经纬度差值
  const L = lon2 - lon1;
  const U1 = Math.atan2((1 - f) * Math.tan(lat1), 1);
  const U2 = Math.atan2((1 - f) * Math.tan(lat2), 1);

  const sinU1 = Math.sin(U1);
  const cosU1 = Math.cos(U1);
  const sinU2 = Math.sin(U2);
  const cosU2 = Math.cos(U2);

  // 初始化迭代变量
  let lambda = L;
  let sinLambda = Math.sin(lambda);
  let cosLambda = Math.cos(lambda);
  let sinSigma = Math.sqrt((cosU2 * sinLambda) ** 2 + (cosU1 * sinU2 - sinU1 * cosU2 * cosLambda) ** 2);
  let cosSigma = sinU1 * sinU2 + cosU1 * cosU2 * cosLambda;
  let sigma = Math.atan2(sinSigma, cosSigma);
  const sinAlpha = cosU1 * cosU2 * sinLambda / sinSigma;
  const cosSqAlpha = 1 - sinAlpha ** 2;
  let cos2SigmaM = cosSigma - 2 * sinU1 * sinU2 / cosSqAlpha;
  const C = f / 16 * cosSqAlpha * (4 + f * (4 - 3 * cosSqAlpha));

  for (let i = 0; i < 1000; i++) {
    const lambdaPrev = lambda;
    lambda = L + (1 - C) * f * sinAlpha * (
      sigma + C * sinSigma * (cos2SigmaM + C * cosSigma * (-1 + 2 * cos2SigmaM ** 2))
    );
    sinLambda = Math.sin(lambda);
    cosLambda = Math.cos(lambda);
    sinSigma = Math.sqrt((cosU2 * sinLambda) ** 2 + (cosU1 * sinU2 - sinU1 * cosU2 * cosLambda) ** 2);
    cosSigma = sinU1 * sinU2 + cosU1 * cosU2 * cosLambda;
    sigma = Math.atan2(sinSigma, cosSigma);
    cos2SigmaM = cosSigma - 2 * sinU1 * sinU2 / cosSqAlpha;

    // 检查收敛
    if (Math.abs(lambda - lambdaPrev) < 1e-12) {
      break;
    }
  }

  // 计算距离
  const uSq = cosSqAlpha * (a ** 2 - b ** 2) / (b ** 2);
  const A = 1 + uSq / 16384 * (4096 + uSq * (-768 + uSq * (320 - 175 * uSq)));
  const B = uSq / 1024 * (256 + uSq * (-128 + uSq * (74 - 47 * uSq)));
  const deltaSigma = B * sinSigma * (cos2SigmaM + B / 4 * (
    cosSigma * (-1 + 2 * cos2SigmaM ** 2) - B / 6 * cos2SigmaM * (-3 + 4 * sinSigma ** 2) * (-3 + 4 * cos2SigmaM ** 2)
  ));

  const s = b * A * (sigma - deltaSigma);
  return s; // 返回距离，单位：米
}


// 飞行点坐标
let flyPointCoordinate = ref({
  latitude: targetCoordinate[0][1],
  longitude: targetCoordinate[0][0],
});
console.log("初始飞行点坐标:", flyPointCoordinate.value);
// OSD 实时坐标
let osdCoordinate = ref({
  latitude: flyPointCoordinate.value.latitude,
  longitude: flyPointCoordinate.value.longitude,
})

// 目标点飞行命令
const flyToCommand = {
  "bid": bid,
  "data": {
    "fly_to_id": fly_to_id,
    "max_speed": 5,
    "points": [
      {
        "height": 50,
        "latitude": flyPointCoordinate.value.latitude,
        "longitude": flyPointCoordinate.value.longitude
      }
    ]
  },
  "tid": tid,
  "timestamp": timestamp(),
  "method": "fly_to_point"
};

// 下一个目标点
const nextTargetPoint = () => {
  if (currentTargetIndex.value++ < targetCoordinate.length) {
    // 更新目标点坐标
    flyPointCoordinate.value.latitude = targetCoordinate[currentTargetIndex.value][1];
    flyPointCoordinate.value.longitude = targetCoordinate[currentTargetIndex.value][0];
    console.log("nextTargetPoint当前目标点坐标:", flyPointCoordinate.value);
    // 更新飞行命令
    flyToCommand.data.points[0].latitude = flyPointCoordinate.value.latitude;
    flyToCommand.data.points[0].longitude = flyPointCoordinate.value.longitude;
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
    flyPointCoordinate.value.latitude = targetCoordinate[0][1];
    flyPointCoordinate.value.longitude = targetCoordinate[0][0];
    currentTargetIndex.value = 0; // 重置索引
    // flyToCommand.data.points[0].latitude = flyPointCoordinate.value.latitude;
    // flyToCommand.data.points[0].longitude = flyPointCoordinate.value.longitude;
    // flyToCommand.timestamp = timestamp();
  }
};


// 检查是否到达目标点
const checkTargetReached = () => {
  const distance = vincentyFormula(
    osdCoordinate.value.latitude,
    osdCoordinate.value.longitude,
    flyPointCoordinate.value.latitude,
    flyPointCoordinate.value.longitude
  );
  console.log("当前OSD坐标:", osdCoordinate.value);
  console.log("当前飞行点坐标:", flyPointCoordinate.value);
  console.log("距离目标点距离：", distance);
  if (distance < 1) { 
    console.log("到达目标点，切换到下一个目标点");
    nextTargetPoint();
  }
};
// 订阅事件主题
const subscribeEvents = () => {
  const eventTopic = `thing/product/${gatewaySN}/events`;
  const dockOsdTopic = `thing/product/${SN.DOCK2_gateway}/osd`; 
  const deviceOsdTopic = `thing/product/${SN.DOCK2_device}/osd`; 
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

  // 订阅机场OSD主题
  client.subscribe(dockOsdTopic, (err) => {
    if (err) {
      console.error("订阅OSD主题失败", err);
    } else {
      console.log("成功订阅OSD主题", dockOsdTopic);
    }
  });

  // 订阅设备OSD主题
  client.subscribe(deviceOsdTopic, (err) => {
    if (err) {
      console.error("订阅设备OSD主题失败", err);
    } else {
      console.log("成功订阅设备OSD主题", deviceOsdTopic);
    }
  });

  // 监听消息
  client.on("message", (topic, message) => {
    const msg = JSON.parse(message.toString());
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
    if (topic === deviceOsdTopic && msg.data) {
      // 提取 height, latitude, longitude
      const height = msg.data.height;
      const latitude = msg.data.latitude;
      const longitude = msg.data.longitude;
      if (latitude && longitude) {
       osdCoordinate.value.latitude = latitude;
       osdCoordinate.value.longitude = longitude;
       console.log(`OSD 实时坐标 - 纬度: ${osdCoordinate.value.latitude}, 经度: ${osdCoordinate.value.longitude}, 高度: ${height}`);
       checkTargetReached();
      }
    }
    if (topic === servicesReplyTopic) {
      console.log("service_reply:", msg);
    }
  });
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