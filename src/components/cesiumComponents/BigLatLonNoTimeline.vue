<template>
  <div class="latlng" >
    <div class="latlngItem">经度：{{ (position || dronePosition).lon }}°</div>
    <div class="latlngItem">纬度：{{ (position || dronePosition).lat }}°</div>
    <div class="latlngItem">视角高：{{ (position || dronePosition).altitude }} m</div>
    <div class="latlngItem">俯仰角：{{ (position || dronePosition).pitch }}°</div>
    <div class="latlngItem">横滚角：{{ (position || dronePosition).roll }}°</div>
    <div class="latlngItem">偏航角：{{ (position || dronePosition).yaw }}°</div>
  </div>
</template>
<script setup>
import { ref,reactive,onMounted,onUnmounted } from 'vue';
import { ElMessage } from 'element-plus';
import MQTT from 'mqtt';
import { ipConfig, SN } from '@/types/ip_sn'
  // 无人机位置空间信息
const props = defineProps({ simulation:Boolean, position:Object })
var dronePosition = reactive({
  lon: 115.8231179,
  lat: 28.7242357,
  altitude: 117.20,
  pitch: 17.20,
  roll: 0.00,
  yaw: 1.00
});
// MQTT配置信息
// const rcProTopic = 'thing/product/' + SN.M3T_gateway + '/osd'; // 遥控器数据
// const m3Topic =  'thing/product/'+ SN.M3T_device + '/osd'; // 无人机数据
const rcProTopic = 'thing/product/' + SN.DOCK2_gateway + '/osd'; 
const m3Topic =  'thing/product/'+ SN.DOCK2_device + '/osd'; 
const mqttTopics = [rcProTopic,m3Topic]; // 订阅的主题列表

// mqtt配置
const options = {
  username: (import.meta.env.LOCAL_MQTT_USERNAME || ''),
  password: (import.meta.env.LOCAL_MQTT_PASSWORD || ''),//密码
  clientId: 'mqttx_6b413e4c',
  connectTimeout: 600000,
  keepalive: 10,//心跳，单位秒
  clean: true,
  reconnectPeriod: 3000,//重连周期,3000毫秒
  resubscribe: true,//如果连接断开并重新连接，则会再次自动订阅已订阅的主题（默认true）
};

// 创建 MQTT 客户端实例
const client = props.simulation ? null : MQTT.connect(`ws://${ipConfig.ip}:8083/mqtt`, options);

// 连接成功的处理
client?.on('connect', () => {
  // ElMessage.success("链接成功");
  mqttTopics.forEach(topic => {
    client.subscribe(topic, (err) => {
      if (!err) {
        // ElMessage.success("订阅成功");
        console.log('connected');
      } else {
        // ElMessage.error("订阅失败");
        console.log(err);
      }
    });
  });
});

// 接收到消息的处理
client?.on('message', (topic, message) => {
  const priData = JSON.parse(message);
  // if (topic === rcPlusTopic || topic === rcProTopic) {
    if ( topic === rcProTopic) {
    // dronePosition.lon = priData.data.longitude.toFixed(7)
    // dronePosition.lat = priData.data.latitude.toFixed(7)
  // } else if (topic === m350rtkTopic || topic === m3Topic) {
  } else if (topic === m3Topic) {
    dronePosition.altitude = priData.data.elevation.toFixed(2)
    dronePosition.pitch = priData.data.attitude_pitch.toFixed(2)
    dronePosition.roll = priData.data.attitude_roll.toFixed(2)
    dronePosition.yaw = priData.data.attitude_head.toFixed(2)
    dronePosition.lon = priData.data.longitude.toFixed(7)
  dronePosition.lat = priData.data.latitude.toFixed(7)
  }
});

// 重连的处理
client?.on('reconnect', () => {
  // ElMessage.warning("重连");
});

// 错误的处理
client?.on('error', (err) => {
  console.error('MQTT 错误:', err);
  // ElMessage.error("MQTT 连接错误");
  // ElMessage.success("MQTT 连接中...");
});
onUnmounted(() => client?.end())
</script>
<style scoped>
.latlng {
  position: fixed;
  min-width: 450px;
  min-height: 30px;
  right: 29%;
  bottom: 1%;
  z-index: 9;
  font-size: 15px;
  background: var(--command-panel-glass);
  border: 1px solid var(--command-border);
  font-variant-numeric: tabular-nums;
  backdrop-filter: blur(10px);
  border-radius: 8px;
  opacity: 1;
  color: var(--command-text);
  padding: 5px;
  box-sizing: border-box;
  display: flex;
  flex-direction: row;
  align-items: flex-end;

}

.latlngItem {
  margin: 2px 0;
  font-size: 13px;
}
  </style>
