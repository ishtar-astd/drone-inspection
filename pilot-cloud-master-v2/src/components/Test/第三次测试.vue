<template>
  <div>
    <div class="infoItem">
      <el-button type="primary" style="width: 240px;" @click="flight_authority_grab">抢夺飞行控制权</el-button>
      <el-button type="primary" style="width: 240px;" @click="grabControlCommand">抢夺云台控制权</el-button>
      <el-button type="primary" style="width: 240px;" @click="drcModeEnter">进入指令飞行控制模式</el-button>
      <el-button type="primary" style="width: 240px;" @click="drcModeExit">退出指令飞行控制模式</el-button>
    </div>
    <div class="infoItem">
      <el-button type="primary" style="width: 240px;" @click="uav_move_command(uav_up)">向上</el-button>
      <el-button type="primary" style="width: 240px;" @click="uav_move_command(uav_down)">向下</el-button>
      <el-button type="primary" style="width: 240px;" @click="uav_move_command(uav_turn_left)">左转</el-button>
      <el-button type="primary" style="width: 240px;" @click="uav_move_command(uav_turn_right)">右转</el-button>
      <el-button type="primary" style="width: 240px;" @click="uav_move_command(uav_camera_up)">云台上仰</el-button>
      <el-button type="primary" style="width: 240px;" @click="uav_move_command(uav_camera_down)">云台俯下</el-button>
    </div>
    <div class="infoItem">
      <el-button @click="drcTakeOff">一键起飞</el-button>
      <el-button @click="goHome">一键返航</el-button>
    </div>
    <div class="infoItem">
      <el-button @click="TargetPoint(flyToCommand1)">第一个点</el-button>
      <el-button @click="TargetPoint(flyToCommand2)">第二个点</el-button>
      <el-button @click="TargetPoint(flyToCommand3)">第三个点</el-button>
      <el-button @click="newPoint">更新航点</el-button>
      <el-button @click="flyToCommandEnd">结束目标点飞行</el-button>

    </div>
    <div class="infoItem">
      <el-button @click="nextTargetPoint">模拟自动执行航线航点</el-button>
    </div>
    <div class="infoItem">
      键盘WASD控制前后左右移动
    </div>
    <div>
      <form id="form">
        <label for="submitFile">
          <div class="lBut"><span>Dock2航线解析</span></div>
        </label>
        <input id="submitFile" type="file" style="display: none" @change="handleFileChange" />
      </form>
    </div>
  </div>
  <div>
    <span class="demonstration">Timestamp</span>
    <div class="demonstration">Value：{{ inTimeMission }}</div>
    <el-date-picker
        v-model="inTimeMission"
        type="datetime"
        placeholder="设置定时任务"
        format="YYYY/MM/DD HH:mm:ss"
      />
    <el-button type="primary" @click="setCircleMission">设置重复循任务</el-button>
    <el-button type="primary" @click="cancelCircleMission">取消重复循任务</el-button>
  </div>
</template>

<script setup>
import MQTT from 'mqtt';
import { uuidv4 } from '@/utils/uuid';
import { ipConfig, SN } from '@/types/ip_sn';
import { computed, onMounted, onUnmounted, ref } from 'vue';
import { ElMessage,ElDatePicker } from 'element-plus';
import { watch } from 'vue';

const inTimeMission = ref('');
const missionTime = ref(0);
// 当时间改变时打印
watch(inTimeMission, (newValue) => {
  const date = new Date(newValue);
  // 转换为时间戳（单位：秒）
  missionTime.value = Math.floor(date.getTime() / 1000);
  console.log('时间戳:', missionTime.value);
});
let intervalId; // 用于保存 setInterval 的返回值

const setCircleMission = () => {
  let num = 1;
  intervalId = setInterval(() => { // 保存返回的定时器 ID
    console.log('定时任务执行' + num++ + '次');
  }, 1000);
};

const cancelCircleMission = () => {
  if (intervalId) { // 检查是否有有效的定时器 ID
    clearInterval(intervalId); // 使用保存的 ID 取消定时器
    console.log('取消定时任务');
  } else {
    console.log('没有正在运行的定时任务');
  }
};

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

let jsonData = ref([]);
let flyPoints = ref([]);
// 将 jsonData 转换为目标点二维数组
const targetOfKmlCoordinate = computed(() => {
  return jsonData.value.map(item => {
    return [item.longitude, item.latitude];
  });
});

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
        console.log('解析后的数据:',  flyPoints.value);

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

let moveSeq = 1;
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
// 目标点数组
const targetCoordinate = [
  [115.81919164512811, 28.717515202371395],
  [115.81930164512811, 28.717515202371395],
  [115.81919164512811, 28.717615202371395],
];

const flyToCommand1 = {
  "bid": bid,
  "data": {
    "fly_to_id": fly_to_id,
    "max_speed": 5,
    "points": [
      {
        "height": 50,
        "latitude": 28.717515202371395,
        "longitude": 115.81919164512811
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
    "max_speed": 5,
    "points": [
      {
        "height": 50,
        "latitude": 28.717515202371395,
        "longitude": 115.81925164512811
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
		"max_speed": 12,
		"points": [
			{
			  "height": 50,
        "latitude": 28.717519202371395,
        "longitude": 115.81919964512811
			}
		]
	},
	"tid": tid,
	"timestamp": timestamp(),
  "method": "fly_to_point_update"
};

// 更新航点
const newPoint = () => {
  client.publish(`thing/product/${gatewaySN}/services`, JSON.stringify(flyToCommand3), { qos: 0 }, (err) => {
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

// 无人机前后左右移动命令
const uav_forward = {
  "seq": 1,
  "method": "stick_control",
  "data": {
    "roll": 1024,
    "pitch": 1684,
    "throttle": 1024,
    "yaw": 1024,
    "gimbal_pitch": 1024
  }
};

const uav_backward = {
  "seq": 2,
  "method": "stick_control",
  "data": {
    "roll": 1024,
    "pitch": 364,
    "throttle": 1024,
    "yaw": 1024,
    "gimbal_pitch": 1024
  }
};

const uav_left = {
  "seq": 3,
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
  "seq": 4,
  "method": "stick_control",
  "data": {
    "roll": 1684,
    "pitch": 1024,
    "throttle": 1024,
    "yaw": 1024,
    "gimbal_pitch": 1024
  }
};


// 定义一个变量来存储定时器的引用
let intervalId = null;

// 定义一个变量来存储当前按下的键
let currentKey = null;

// 定义一个函数来发送命令
const sendCommand = (key) => {
  switch (key.toLowerCase()) {
    case 'w':
      uav_move_command(uav_forward);
      ElMessage.success('前进');
      break;
    case 's':
      uav_move_command(uav_backward);
      ElMessage.success('后退');
      break;
    case 'a':
      uav_move_command(uav_left);
      ElMessage.success('左移');
      break;
    case 'd':
      uav_move_command(uav_right);
      ElMessage.success('右移');
      break;
  }
};

// 定义键盘按下事件的处理函数
const handleKeyPress = (event) => {
  const key = event.key.toLowerCase();
  // 只处理 WASD 键
  if (['w', 'a', 's', 'd'].includes(key)) {
    // 如果已经有定时器在运行，先清除
    if (intervalId) {
      clearInterval(intervalId);
    }

    // 记录当前按下的键
    currentKey = key;

    // 启动定时器，每隔一定时间发送命令
    intervalId = setInterval(() => {
      if (currentKey) {
        sendCommand(currentKey);
      }
    }, 100); // 每100毫秒发送一次命令，可以根据需要调整时间间隔
  }
};

// 定义键盘松开事件的处理函数
const handleKeyRelease = (event) => {
  const key = event.key.toLowerCase();
  // 只处理 WASD 键
  if (['w', 'a', 's', 'd'].includes(key)) {
    // 清除定时器，停止发送命令
    if (intervalId) {
      clearInterval(intervalId);
      intervalId = null;
    }

    // 清除当前按下的键
    currentKey = null;
  }
};

// 在组件挂载时添加键盘事件监听器
onMounted(() => {
  window.addEventListener('keydown', handleKeyPress);
  window.addEventListener('keyup', handleKeyRelease);
});

// 在组件卸载时移除监听器
onUnmounted(() => {
  window.removeEventListener('keydown', handleKeyPress);
  window.removeEventListener('keyup', handleKeyRelease);
});

// 订阅事件主题
const subscribeEvents = () => {
  const eventTopic = `thing/product/${gatewaySN}/events`;
  const osdTopic = `thing/product/${SN.DOCK2_device}/osd`; 
  const servicesReplyTopic = `thing/product/${SN.DOCK2_device}/services_reply`; 

  client.subscribe(eventTopic, (err) => {
    if (err) {
      console.error("订阅事件主题失败", err);
    } else {
      console.log("成功订阅事件主题", eventTopic);
    }
  });

  client.subscribe(servicesReplyTopic, (err) => {
    if (err) {
      console.error("订阅事件回复主题失败", err);
    } else {
      console.log("成功订阅事件回复主题", servicesReplyTopic);
    }
  });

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
    // console.log(`收到消息：主题=${topic}, 内容=${JSON.stringify(msg)}`);
    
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

    if(topic === servicesReplyTopic)
    {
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