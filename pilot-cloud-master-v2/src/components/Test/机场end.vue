<template>
  <div>
    <div class="infoItem">
      <el-button type="primary" style="width: 240px;" @click="flight_authority_grab">抢夺飞行控制权</el-button>
      <el-button type="primary" style="width: 240px;" @click="grabControlCommand">抢夺云台控制权</el-button>
    </div>
    <div class="infoItem">
      <el-radio-group v-model="reset_mode" size="small">
        <el-radio-button label="回中" value="0" />
        <el-radio-button label="向下" value="1" />
        <el-radio-button label="偏航回中" value="2" />
        <el-radio-button label="俯仰向下" value="3" />
      </el-radio-group>
    </div>
    <div class="infoItem">
      <el-input v-model="targetPointString" style="width: 240px" placeholder="gcj02坐标系" />
      <el-button type="primary" style="width: 240px;" @click="drcTakeOff">一键起飞</el-button>
    </div>
    <div class="infoItem">
      <el-button type="primary" style="width: 240px;" @click="goHome">一键返航</el-button>
    </div>
    <div class="infoItem">
      <el-button type="primary" style="width: 240px;" @click="drcFlyToPoint">目标点飞行</el-button>
    </div>
    <div class="infoItem">
      <el-button type="primary" style="width: 240px;" @click="drcModeEnter">进入指令飞行模式</el-button>
      <el-button type="primary" style="width: 240px;" @click="drcModeExit">退出指令飞行模式</el-button>
    </div>
    <div class="infoItem">
      <el-button type="primary" style="width: 240px;" @click="uav_move_command(uav_up)">向上</el-button>
      <el-button type="primary" style="width: 240px;" @click="uav_move_command(uav_down)">向下</el-button>
      <el-button type="primary" style="width: 240px;" @click="uav_move_command(uav_left)">向左</el-button>
      <el-button type="primary" style="width: 240px;" @click="uav_move_command(uav_right)">向右</el-button>
      <el-button type="primary" style="width: 240px;" @click="uav_move_command(uav_front)">向前</el-button>
      <el-button type="primary" style="width: 240px;" @click="uav_move_command(uav_back)">向后</el-button>
      <el-button type="primary" style="width: 240px;" @click="uav_move_command(uav_turn_left)">左转</el-button>
      <el-button type="primary" style="width: 240px;" @click="uav_move_command(uav_turn_right)">右转</el-button>
      <el-button type="primary" style="width: 240px;" @click="uav_move_command(uav_camera_up)">云台上仰</el-button>
      <el-button type="primary" style="width: 240px;" @click="uav_move_command(uav_camera_down)">云台俯下</el-button>
    </div>
    <div class="infoItem">
      <el-button type="primary" style="width: 240px;">心跳检测已启动</el-button>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, watch, computed } from 'vue';
import MQTT from 'mqtt';
import { uuidv4 } from '@/utils/uuid';
import { ElMessage } from 'element-plus';``
import { ipConfig, SN } from '@/types/ip_sn';
import { gcj02towgs84 } from '@/vendors/coordtransform';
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
const fly_to_id = uuidv4();
const timestamp = () => new Date().getTime(); // 动态获取时间戳

const gatewaySN = SN.DOCK2_gateway;

const targetPointString = ref('')
const WGS84Point = computed(() => {
  if (targetPointString.value) {
    const [lon, lat] = targetPointString.value.split(',').map(Number);
    console.log('lon, lat',  gcj02towgs84(lon, lat));
    return gcj02towgs84(lon, lat);
  }
  return [undefined, undefined]; // 默认值
});
// 云台负载控制权抢夺
const commandData = {
  "bid": bid,
  "data": {
    "payload_index": "81-0-0"
  },
  "tid": tid,
  "timestamp": timestamp(),
  "method": "payload_authority_grab"
};

// 一键起飞
const takeoffCommand = {
  "bid": bid,
  "data": {
    "commander_flight_height": 50, // 全局生效
    "commander_mode_lost_action": 1, // 指点飞行失控动作,{"0":"继续执行指点飞行任务","1":"退出指点飞行任务，执行普通失控行为"}
    "commander_flight_mode": 1, // {"0":"智能高度飞行","1":"设定高度飞行"}
    "flight_id": "ABDEAC21DCADDA",
    "max_speed": 5,
    "rc_lost_action": 0, //  {"0":"悬停","1":"着陆(降落)","2":"返航"}
    "rth_mode": 1, // {"0":"智能高度","1":"设定高度"}
    "rth_altitude": 50, // 返航高度
    "security_takeoff_height": 40, // 相对(机场)起飞点的高度（ALT），飞行器先升到特定的高度，然后再飞向目标点。 和commander_flight_height谁的值更大就用谁
    "target_height": 50, // 目标点高度（椭球高），使用 WGS84 模型，飞行器到点后默认行为：悬停
    "target_latitude": 28.717515202371395, // 目标点经度，角度值，东经是正，西经是负，精度到小数点后6位
    "target_longitude": 115.81919164512811, // 目标点纬度，角度值，南纬是负，北纬是正，精度到小数点后6位
    "simulate_mission": {
      "is_enable": 1, // {"0":"不开启","1":"开启"}
      "latitude":  28.717515202371395,
      "longitude":  115.81919164512811,
           // "latitude":  WGS84Point.value[1],
      // "longitude":  WGS84Point.value[0],
    }
  },
  "tid": tid,
  "timestamp": timestamp(),
  "method": "takeoff_to_point"
};

const drcTakeOff = () => {
  const topic = `thing/product/${gatewaySN}/services`;
  console.log('takeoffCommand', takeoffCommand);
  client.publish(topic, JSON.stringify(takeoffCommand), { qos: 0 }, (err) => {
    if (err) {
      console.error('一键起飞失败', err);
    } else {
      console.log('一键起飞成功');
    }
  });
  console.log('takeoffCommand', WGS84Point.value);
};

// 目标点飞行
const flyToCommand = {
  "bid": bid,
  "data": {
    "fly_to_id": fly_to_id,
    "max_speed": 5,
    "points": [
      {
        "height": 50,
        "latitude":  28.717515202371395,
        "longitude":  115.81919164512811,
      }
    ]
  },
  "tid": tid,
  "timestamp": timestamp(),
  "method": "fly_to_point"
};

const drcFlyToPoint = () => {
  client.publish(`thing/product/${gatewaySN}/services`, JSON.stringify(flyToCommand), { qos: 0 }, (err) => {
    if (err) {
      console.log("消息发布失败", err);
    } else {
      console.log("发送授权请求", commandData);
    }
  });
};

// 重置云台
const reset_mode = ref(0); //  {"0":"回中","1":"向下","2":"偏航回中","3":"俯仰向下"}
const payloadCommand = {
  "bid": bid,
  "data": {
    "payload_index": "81-0-0",
    "reset_mode": reset_mode.value
  },
  "tid": tid,
  "timestamp": timestamp(),
  "method": "gimbal_reset"
};

const sendResetCommand = () => {
  const topic = `thing/product/${gatewaySN}/services`;
  console.log('payloadCommand', payloadCommand);
  client.publish(topic, JSON.stringify(payloadCommand), { qos: 0 }, (err) => {
    if (err) {
      ElMessage.error('无法重置云台');
      console.error('无法重置云台', err);
    } else {
      console.log('云台重置成功');
      ElMessage.success('云台重置成功');
    }
  });
};

let moveSeq = 1;
// 无人机前后移动
// 1024为中值（无动作），数值增大表示向前俯冲，减小表示向后抬头。
const uav_front = {
  "seq": moveSeq++,
  "method": "stick_control",
  "data": {
    "roll": 1024, // 控制飞行器横滚（表现为左右平移）
    "pitch": 1684, // 控制飞行器俯仰（表现为前后平移）
    "throttle": 1024, // 控制飞行器升降
    "yaw": 1024, // 控制飞行器偏航（表现为左右旋转）
    "gimbal_pitch": 1024 // 控制云台俯仰
  }
};

const uav_back = {
  "seq": moveSeq++,
  "method": "stick_control",
  "data": {
    "roll": 1024,
    "pitch": 364,
    "throttle": 1024,
    "yaw": 1024,
    "gimbal_pitch": 1024
  }
};

// 无人机上下移动
// 杆量范围[1024±660]，1024为悬停状态，数值增大表示升高，减小表示降低。
const uav_up = {
  "seq": moveSeq++,
  "method": "stick_control",
  "data": {
    "roll": 1024, // 控制飞行器横滚（表现为左右平移）
    "pitch": 1024, // 控制飞行器俯仰（表现为前后平移）
    "throttle": 1684, // 控制飞行器升降
    "yaw": 1024, // 控制飞行器偏航（表现为左右旋转）
    "gimbal_pitch": 1024 // 控制云台俯仰
  }
};

const uav_down = {
  "seq": moveSeq++,
  "method": "stick_control",
  "data": {
    "roll": 1024,
    "pitch": 1024,
    "throttle": 364,
    "yaw": 1024,
    "gimbal_pitch": 1024
  }
};

// 左右平移
// 1024为中值（无动作），数值增大表示向右倾斜，减小表示向左倾斜。
const uav_left = {
  "seq": moveSeq++,
  "method": "stick_control",
  "data": {
    "roll": 364,
    "pitch": 1024,
    "throttle": 1024,
    "yaw": 1024,
    "gimbal_pitch": 1024
  }
};

const uav_right = {
  "seq": moveSeq++,
  "method": "stick_control",
  "data": {
    "roll": 1684,
    "pitch": 1024,
    "throttle": 1024,
    "yaw": 1024,
    "gimbal_pitch": 1024
  }
};

// 左右旋转
// 1024为中值（无动作），数值增大表示顺时针旋转，减小表示逆时针旋转。
const uav_turn_left = {
  "seq": moveSeq++,
  "method": "stick_control",
  "data": {
    "roll": 1024,
    "pitch": 1024,
    "throttle": 1024,
    "yaw": 364,
    "gimbal_pitch": 1024
  }
};

const uav_turn_right = {
  "seq": moveSeq++,
  "method": "stick_control",
  "data": {
    "roll": 1024,
    "pitch": 1024,
    "throttle": 1024,
    "yaw": 1684,
    "gimbal_pitch": 1024
  }
};

// 云台俯仰
// 1024为中值（无动作），数值增大表示云台上仰，减小表示下俯。
const uav_camera_up = {
  "seq": moveSeq++,
  "method": "stick_control",
  "data": {
    "roll": 1024,
    "pitch": 1024,
    "throttle": 1024,
    "yaw": 1024,
    "gimbal_pitch": 1684
  }
};

const uav_camera_down = {
  "seq": moveSeq++,
  "method": "stick_control",
  "data": {
    "roll": 1024,
    "pitch": 1024,
    "throttle": 1024,
    "yaw": 1024,
    "gimbal_pitch": 364
  }
};

const uav_move_command = (uav_command) => {
  client.publish(`thing/product/${gatewaySN}/drc/down`, JSON.stringify(uav_command), { qos: 0 }, (err) => {
    console.log('uav_move_command', uav_command);
    if (err) {
      console.log("消息发布失败", err);
    } else {
      console.log("发送授权请求", commandData);
    }
  });
};

watch(reset_mode, (newVal) => {
  console.log('reset_mode', newVal);
  payloadCommand.data.reset_mode = Number(newVal);
  sendResetCommand();
});



// 抢夺飞行控制权
const flight_authority_grab = () => {
  const flightAuthorityGrabMessage = {
    "bid": bid,
    "data": {},
    "tid": tid,
    "timestamp": timestamp(),
    "method": "flight_authority_grab"
  };
  client.publish(
    `thing/product/${gatewaySN}/services`,
    JSON.stringify(flightAuthorityGrabMessage),
    { qos: 0 },
    (err) => {
      if (err) {
        console.error("抢夺飞行控制权请求发送失败", err);
      } else {
        console.log("抢夺飞行控制权请求发送成功", flightAuthorityGrabMessage);
      }
    }
  );
};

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

  // 进入指令飞行控制模式
const drcModeEnter = () => {
  const drcModeExitMessage = {
	"bid": bid,
	"data": {
		"hsi_frequency": 1,
		"mqtt_broker": {
			"address": `ws://${ipConfig.ip}:8083/mqtt`,
			"client_id": "drc-" + (import.meta.env.VITE_SN_DOCK2_GATEWAY || ''),
			"enable_tls": false,
			"expire_time": 1672744922,
			"password": (import.meta.env.LOCAL_MQTT_PASSWORD || ''),
			"username": (import.meta.env.LOCAL_MQTT_USERNAME || '')
		},
		"osd_frequency": 10
	},
	"tid": tid,
	"timestamp": timestamp,
	"method": "drc_mode_enter"
}
  client.publish(
    `thing/product/${gatewaySN}/services`,
    JSON.stringify(drcModeExitMessage),
    { qos: 0 },
    (err) => {
      if (err) {
        console.error("进入指令飞行控制模式请求发送失败", err);
      } else {
        console.log("进入指令飞行控制模式请求发送成功", drcModeExitMessage);
      }
    })
  };
  // 退出指令飞行控制模式
  const drcModeExit = () => {
  const drcModeExitMessage = {
	"bid": bid,
	"data": {},
	"tid": tid,
	"timestamp": 1654070968655,
	"method": "drc_mode_exit"
}
  client.publish(
    `thing/product/${gatewaySN}/services`,
    JSON.stringify(drcModeExitMessage),
    { qos: 0 },
    (err) => {
      if (err) {
        console.error("退出指令飞行控制模式请求发送失败", err);
      } else {
        console.log("退出指令飞行控制模式请求发送成功", drcModeExitMessage);
      }
    })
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
onMounted(()=>{
  sendHeartbeat();
  setInterval(() => {
    sendHeartbeat();
  }, 60000);
  flight_authority_grab();
})
</script>