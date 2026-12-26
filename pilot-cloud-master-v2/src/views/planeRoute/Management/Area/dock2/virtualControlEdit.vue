<script setup>
import useDockDRCStore from '@/store/editOrOnduty/dockDRC';
import { ref,watch ,defineEmits} from 'vue';
import { BorderBox10 } from '@kjgl77/datav-vue3';
import useLineStore from '@/store/editOrOnduty/line';
import { convertSecondsToTime } from '@/utils/times/secondTotime'
const emits = defineEmits(['takeoff'])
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

const drcTakeOff = () => {
  const topic = `thing/product/${gatewaySN}/services`;
  console.log('takeoffCommand', takeoffCommand);
       // 触发 takeoff 事件
      emits('takeoff');
  client.publish(topic, JSON.stringify(takeoffCommand), { qos: 0 }, (err) => {
    if (err) {
      console.error('一键起飞失败', err);
    } else {
      console.log('一键起飞成功');
           // 触发 takeoff 事件
      // emits('takeoff');
    }
  });
};
</script>

<template>
  <BorderBox10 style="position: absolute; min-width: 450px; min-height: 200px; width: 480px; top: -4px; left: 325px; background-color: rgba(49, 68, 83,0.8); overflow: hidden; z-index: 9;">
    <div class="dutyTitle">远程飞行</div>
    <div class="container">
      <div class="left-side">
        <div class="infoItem">
          <div class="infoName">失联动作</div>
          <el-select v-model="RCLostActionType" placeholder="请选择失联动作" size="small" style="width: 80%;">
            <el-option v-for="item in RCLostActionTypeOptions" :key="item.value" :label="item.label" :value="item.value" />
          </el-select>
        </div>
        <el-button type="primary" style="margin-top: 10px; width: 80%;height:80px ;" @click="drcTakeOff">
          <img src="../../../../../assets/icons/takeoff.png" alt="一键起飞" style="width: 20px; height: 20px; margin-right: 5px;">
          <div style="font-size: large;font-weight: bold;">一键起飞</div>
        </el-button>
      </div>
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
  margin: 5px;
  margin-top: 15px;
  font-size: 18px;
  font-weight: bold;
  font-style: normal;
  text-align: center;
  color: #ffffff;
}

.container {
  display: flex;
  /* justify-content: space-between; */
  gap: -5px;
  padding: 10px;
}

.left-side{
  width: 45%;
  margin-left: 20px;
}
 .right-side {
  width: 45%;
}

.infoItem {
  margin-bottom: 10px;
  padding: 5px;
  border-radius: 6px;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
}

.infoName {
  font-size: 12px;
  color: white;
  text-align: left;
  margin-bottom: 4px;
  font-weight: bold;
}
</style>