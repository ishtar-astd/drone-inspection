<script setup>
import {onMounted, onUnmounted, ref} from 'vue';
import {useRoute} from 'vue-router'
import InspectionVideo from '../../InspectionVideo.vue'
const previewVideo = ref(false)
const inspection = import.meta.env.MODE === 'inspection' || useRoute().query.inspection === '1'
const editor = ref(null)
import mainBody from '../Line/LineManage.vue' 
import stream from '../../LiveStream/rtmp_flv.vue' 
import uavInfo from './droneInfo.vue' 
import imgList from './imgList.vue' 
import dutyList from './dutyList.vue' 
import lineEditPanel from './lineEditPanel.vue'
import esriMap from './esriMap.vue'
import areaEditPanel from './areaEditPanel.vue';
import { BorderBox8 } from "@kjgl77/datav-vue3";
import changeButton from '../../../../components/changeMainAndAssiant/changeButton.vue'
import useLineStore from "@/store/editOrOnduty/line"
import useModeChangeStore from './changeMode'
import latlon from '@/components/cesiumComponents/BigLatLonNoTimeline.vue'
import latlon124 from '@/components/cesiumComponents/ShowLatLonNoTimeline.vue'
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
const client = inspection ? null : MQTT.connect(`ws://${ipConfig.ip}:8083/mqtt`, options);

// 创建 bid、tid 及 timestamp
const bid = uuidv4();
const fly_to_id = uuidv4();
const tid = uuidv4();
const timestamp = () => new Date().getTime(); // 动态获取时间戳
const gatewaySN = SN.DOCK2_gateway;
const isMain = ref(true)
const isAssit = ref(true)
let currentTargetIndex = ref(0);
// 主副窗口切换
const StatusChange = () => {
  isAssit.value = !isAssit.value 
  isMain.value = !isMain.value
}
// 模块状态仓库获取
let lineStore = useLineStore()
let modeChangeStore = useModeChangeStore()
// 目标点数组
var targetCoordinate = [
  // [115.81934375301512,28.717630935233093],
  // [115.81887491620395,28.717652992422376],
  // [115.81933307510965,28.7174676231296],
  [115.81887080664865,28.717773436787652],
  [115.8194011978631,28.717284741574066],
  [115.81942221627723,28.71773149876435]
];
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
  if (client) subscribeEvents();
})
onUnmounted(() => client?.end())
</script>

<template>
<!-- <div v-if="lineStore.is_edit || areaStore.is_edit"> -->
<div v-if="inspection || lineStore.is_edit" :class="{'native-inspection':inspection}">
  <InspectionVideo v-if="previewVideo" preview @plan="previewVideo=false"/>
  <div v-show="!previewVideo" class="layout">
    <div class="newMinBody">
      <!-- <mainBody /> -->
       <esriMap ref="editor" :inspection="inspection"/>
      <latlon :simulation="inspection"/>
    </div>
    <div v-if="inspection || modeChangeStore.is_lineMode">
      <lineEditPanel :inspection="inspection" @draw="editor?.beginInspection()" @fly="editor?.previewInspection()" @preview="previewVideo=true"/>
    </div>
    <div v-else>
      <areaEditPanel></areaEditPanel>
    </div>
  </div>
</div>
<div v-else >
  <div class="layout">
    <div class="dutyProcess">
      <dutyList></dutyList>
    </div>
    <div class="mainBody" v-if="isMain">
      <changeButton style="bottom: 70px; right: 25px;" @click="StatusChange"></changeButton>
      <!-- <mainBody /> -->
      <esriMap />
      <latlon></latlon>
    </div>
    <div class="mainBody" v-if="!isMain">
      <latlon124></latlon124>
    </div>
    <div class="stream" v-if="!isAssit" >
      <changeButton @click="StatusChange"></changeButton>
      <!-- <mainBody /> -->
       <esriMap />
    </div>
      <uavInfo></uavInfo>
    <div class="stream" v-if="isAssit" @click="StatusChange">
    <BorderBox8 style="position: absolute;background-color: var(--command-panel);text-align: left;width: 250px;height: 250px;resize: none;overflow: hidden;box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);text-align: center;border-radius: 8px;cursor: move;color: white;z-index: 9;margin: 0px;margin-top: -1px;margin-left: -1px;padding: 3px;">
      <stream />
    </BorderBox8>
  </div>
  <div class="mainBody" v-if="!isMain" @click="StatusChange">
    <BorderBox8 style="position: absolute;background-color: var(--command-panel);text-align: left;width: 815px;resize: none;overflow: hidden;box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);text-align: center;border-radius: 8px;cursor: move;color: white;z-index: 9;margin: 0px;margin-top: -1px;margin-left: -1px;padding: 3px;">
      <stream />
      <latlon124></latlon124> 
    </BorderBox8>
  </div>
    <imgList></imgList>
  </div>
</div>
</template>

<style scoped>
.native-inspection { width:100%; height:100%; }
.native-inspection .newMinBody { width:calc(100% - max(18.8%,252px) - 4px); left:0; right:auto; margin-left:0; }
.layout {
  padding: 0px;
  margin: 0px;
  width: 100%;
  height: 100%;
  overflow: hidden;
  background: rgba(255, 255, 255, 0.05);
}
.dutyProcess {
  position: absolute;
  min-width: 18.52%;
  height: 65%;
  top: 33.5%;
  left: 0px;
  background-color: color-mix(in srgb, var(--command-panel) 80%, transparent);
  overflow: hidden;
  border-radius: 5px;
  margin: 5px;
  padding: 5px;
}

.mainBody {
  position: absolute;
  width: 60.70%; 
  /* dell 5520上显示63%合适 */
  min-height: 63%;
  height: 68%;
  top: 0px;
  right: 19.2%; 
  background-color: color-mix(in srgb, var(--command-panel) 80%, transparent);
  overflow: hidden;
  border-radius: 5px;
  margin: 5px;
  padding: 5px;
}
.newMinBody{
  position: absolute;
  width: 82%; 
  height: 99%;
  top: 0px;
  right: 18.5%; 
  background-color: color-mix(in srgb, var(--command-panel) 80%, transparent);
  overflow: hidden;
  border-radius: 5px;
  margin: 5px;
  padding: 5px;
}
.editMainBody {
  position: absolute;
  width: 98%;
  height: 98%;
  top: 0px;
  right: 15.0%;
  background-color: color-mix(in srgb, var(--command-panel) 80%, transparent);
  overflow: hidden;
  border-radius: 5px;
  margin: 5px;
  padding: 5px;
}

.droneinfo {
  position: absolute;
  min-width: 14.0625%; /* 250px / 1760px */
  min-height: 98.5%;
  top: 0px;
  right: 0px;
  background-color: color-mix(in srgb, var(--command-panel) 80%, transparent);
  border-radius: 5px;
  margin: 5px;
  padding: 5px;
}

/* 设备信息标题 */
.InfoTitle {
  position: relative;
  display: flex;
  justify-content: space-evenly;
  margin: 5px;
  padding: 5px;
  font-size: 20px;
  font-style: normal;
  text-align: left;
  color: #40a797;
}

/* 无人机信息 */
.info {
  position: absolute;
  margin: 5px;
  padding: 5px;
  font-size: 15px;
  font-style: normal;
  text-align: left;
  color: #40a797;
}

.stream{
    position: absolute;
    min-width: 250px;
    min-height: 250px;
    height: 250px;
    top: 0px;
    left: 0px;
    background-color: color-mix(in srgb, var(--command-panel) 80%, transparent);
    overflow: hidden;
    margin: 5px;
    border-radius: 5px;
    padding: 1px;
}
</style>
