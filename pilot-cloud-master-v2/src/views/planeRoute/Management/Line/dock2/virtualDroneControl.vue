<script setup>
import { BorderBox10 } from '@kjgl77/datav-vue3';
import useLineStore from '@/store/editOrOnduty/line';
import { convertSecondsToTime } from '@/utils/times/secondTotime'
const lineStore = useLineStore();
const times = convertSecondsToTime(lineStore.lineLength/lineStore.velocity)

import { defineEmits, onMounted, onUnmounted, ref } from 'vue';
import { ElMessage } from 'element-plus';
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
const fly_to_id = uuidv4();
const timestamp = () => new Date().getTime(); // 动态获取时间戳
// 是否进入drc模式
const isDrcMode = ref(false);
const gatewaySN = SN.DOCK2_gateway;
// defineEmits是一个用于定义组件可以触发的自定义事件的函数
const emits = defineEmits(['sendKey', 'sendCameraKey','goHome']);

const sendKeys = (key) => {
  // 首先检查是否需要进入Drc模式并获取权限
  const ensureDrcMode = () => {
      if(!isDrcMode.value) {
          drcModeEnter();
          flight_authority_grab();
      }
  };
  
  switch(key.toLowerCase()) {
    case 'q':
      ensureDrcMode();
      uav_move_command(uav_turn_left);
      break;
    case 'w':
      ensureDrcMode();
      uav_move_command(uav_front);
      break;
    case 'e':
      ensureDrcMode();
      uav_move_command(uav_turn_right);
      break;
    case 'a':
      ensureDrcMode();
      uav_move_command(uav_left);
      break;
    case 's':
      ensureDrcMode();
      uav_move_command(uav_back);
      break;
    case 'd':
      ensureDrcMode();
      uav_move_command(uav_right);
      break;
    case 'z':
      ensureDrcMode();
      uav_move_command(uav_down);
      break;
    case 'c':
      ensureDrcMode();
      uav_move_command(uav_up);
      break;
    case 'b':
      stopFlyToCommandEnd();
      ElMessage.success('急停成功，可选择是否返航或悬停');
      break;
  }
  emits('sendKey', key);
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
  // 一键返航
const goHome = () => {
  const goHomeMessage = {
    "data": {},
    "method": "return_home"
  }
  drcModeExit(); // 退出指令飞行控制模式
  isDrcMode.value = false; // 设置为非Drc模式
  lineStore.showVirtualControlEdit = true
  // emit('goHome',isShow)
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
  ElMessage.success('一键返航成功');
}
  const sendCameraKey = (key) => {
    switch(key){
      case 'ArrowUp':
        uav_move_command(uav_camera_up)
        ElMessage.success('相机上3弧度');
        break;
      case 'ArrowDown':
        uav_move_command(uav_camera_down)
        ElMessage.success('相机下3弧度');
        break;
    }
    emits('sendCameraKey', key);
  };
  // 定义一个处理键盘事件的函数
const handleKeyPress = (event) => {
    // 首先检查是否需要进入Drc模式并获取权限
  const ensureDrcMode = () => {
      if(!isDrcMode.value) {
          drcModeEnter();
          flight_authority_grab();
      }
  };
  switch (event.key) {
    case 'Q':
    case 'q':
      emits('sendKey', 'q');
      ensureDrcMode();
      uav_move_command(uav_turn_left);
      break;
    case 'W':
    case 'w':
      emits('sendKey', 'w');
      ensureDrcMode();
      uav_move_command(uav_front);
      break;
    case 'E':
    case 'e':
      emits('sendKey', 'e');
      ensureDrcMode();
      uav_move_command(uav_turn_right);
      break;
    case 'A':
    case 'a':
      emits('sendKey', 'a');
      ensureDrcMode();
      uav_move_command(uav_left);
      break;
    case 'S':
    case 's':
      emits('sendKey', 's');
      ensureDrcMode();
      uav_move_command(uav_back);
      break;
    case 'D':
    case 'd':
      emits('sendKey', 'd');
      ensureDrcMode();
      uav_move_command(uav_right);
      break;
    case 'Z':
    case 'z':
      emits('sendKey', 'z');
      ensureDrcMode();
      uav_move_command(uav_down);
      break;
    case 'C':
    case 'c':
      emits('sendKey', 'c');
      ensureDrcMode();
      uav_move_command(uav_up);
      break;
    case 'B':
    case 'b':
      stopFlyToCommandEnd();
      ElMessage.success('原地降落成功，可选择是否返航或悬停');
      emits('sendKey', 'b');
      break;
    // 添加对方向键的监听
    case 'ArrowUp':
      emits('sendCameraKey', 'ArrowUp');
      break;
    case 'ArrowDown':
      emits('sendCameraKey', 'ArrowDown');
      break;
    case 'ArrowLeft':
      emits('sendCameraKey', 'ArrowLeft');
      break;
    case 'ArrowRight':
      emits('sendCameraKey', 'ArrowRight');
      break;
  }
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
      console.log("发送授权请求", uav_command);
    }
  });
};


// 在组件挂载时添加键盘事件监听器
onMounted(() => {
  sendHeartbeat();
  setInterval(() => {
    sendHeartbeat();
  }, 60000);
  window.addEventListener('keydown', handleKeyPress);
});

// 在组件卸载时移除监听器
onUnmounted(() => {
  window.removeEventListener('keydown', handleKeyPress);
});
</script>
<template>
<BorderBox10 style="position: absolute;min-width: 250px;min-height: 200px;width: 300px;top: -4px;left: 505px;background-color: rgba(49, 68, 83,0.01);overflow: hidden;z-index: 9;">
	<div class="dutyTitle">远程飞行</div>
    <div class="virtualKeyboard">
      <div class="row">
        <button class="key" @click="sendKeys('q')">
          Q
          <span>左转</span>
        </button>
        <button class="key" @click="sendKeys('w')">
          W
          <span>前进</span>
        </button>
        <button class="key" @click="sendKeys('e')">
          E
          <span>右转</span>
        </button>
        <button class="key" @click="sendKeys('c')">
          C
          <span>上升</span>
        </button>
        <button class="key long-key" style="font-size: 12px;font-weight: bold;" @click="goHome()">
          返航
        </button>
      </div>
      <div class="row">
        <button class="key" @click="sendKeys('a')">
          A
          <span>左移</span>
        </button>
        <button class="key" @click="sendKeys('s')">
          S
          <span>后退</span>
        </button>
        <button class="key" @click="sendKeys('d')">
          D
          <span>右移</span>
        </button>
        <button class="key" @click="sendKeys('z')">
          Z
          <span>下降</span>
        </button>
        <button class="key long-key" style="background-color: rgba(255, 0, 0, 0.8);" @click="sendKeys('b')">
          B
          <span>急停</span>
        </button>
 
      </div>
      <div class="camera">
        <div class="row camera-controls">
        <button class="key" @click="sendCameraKey('ArrowUp')">
          <el-icon><CaretTop /></el-icon>
          <span>相机上</span>
        </button>
        <button class="key" @click="sendCameraKey('ArrowDown')">
          <el-icon><CaretBottom /></el-icon>
          <span>相机下</span>
        </button>
        <button class="key" @click="sendCameraKey('ArrowLeft')">
          <el-icon><CaretLeft /></el-icon>
          <span>相机左</span>
        </button>
        <button class="key" @click="sendCameraKey('ArrowRight')">
          <el-icon><CaretRight /></el-icon>
          <span>相机右</span>
        </button>
      </div>
      </div>
    </div>
</BorderBox10>
</template>
<style scoped>
.dutyTitle{
  margin: 5px;
  margin-top: 15px;
  font-size: 18px;
  font-weight: bold;
  font-style: normal;
  text-align: center;
  /* 字体颜色 */
  color: #ffffff;
}
.dutyList{
    margin: 10px;
}
.sumInfo{
    font-size: 15px;
    color: #ffffff;
    margin-left: 16%;
}
.duty{
    font-size: 12px;
    font-style: normal;
    font-weight: bold;
    text-align: left;
    background-color: rgba(00, 00, 00, 0.5);
    padding: 5px;
    margin: 2px;
    border-radius: 2px;
    color: white;
}
.percentage-value {
  display: block;
  margin-top: 5px;
  color: white;
  font-size: 14px;
}
.percentage-label {
  display: block;
  margin-top: 10px;
  font-size: 6px;
}
.demo-progress .el-progress--line {
  margin-bottom: 5px;
  max-width: 60px;
}
.demo-progress .el-progress--circle {
  margin-right: 5px;
}
.virtualKeyboard {
    display: flex;
    flex-direction: column;
    align-items: center;
    width:250px;
    padding: 5px;
    justify-content: center;
    margin: 5px;
    margin-top: 20px;
    margin-left: 25px;
}
.item{
    display: flex;
    flex-direction: column;
    align-items: center;
    margin: 5px;
}
.row {
  display: flex;
  justify-content: center;
  margin-bottom: 10px;
}

.key {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  margin: 0 5px;
  padding: 3px 7px;
  font-size: 8;
  border: 1px solid #ddd;
  border-radius: 5px;
  background-color: #fff;
  transition: background-color 0.3s;
}

.key:hover {
  background-color: #f0f0f0;
}

.long-key {
  width: 50px;
}

.camera-controls .key {
  padding: 5px;
  font-size: 8px;
}

.key span {
  margin-top: 5px;
  font-size: 8px;
  color: #666;
}
</style>