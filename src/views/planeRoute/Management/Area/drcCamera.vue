<script setup>
import { ref,onMounted, onUnmounted,watch } from 'vue';
import MQTT from 'mqtt';
import { uuidv4 } from '@/utils/uuid';
import { ElMessage } from 'element-plus';
import { ipConfig, SN } from '@/types/ip_sn'
// MQTT配置信息
const options = {
  username: (import.meta.env.LOCAL_MQTT_USERNAME || ''),
  password: (import.meta.env.LOCAL_MQTT_PASSWORD || ''),
  clientId: 'mqttx_94fa6436',
  connectTimeout: 600000,
  keepalive: 10,
  clean: true,
  reconnectPeriod: 3000,
  resubscribe: true,
};

// 创建MQTT客户端实例
const client = MQTT.connect(`ws://${ipConfig.ip}:8083/mqtt`, options);

// 创建bid、tid及timestamp
const bid = uuidv4();
const tid = uuidv4();
const timestamp = new Date().getTime();

const gatewaySN = SN.M3T_gateway;
// 控制权请求
const commandData = {
  "bid": bid,
  "data": {
    "user_id": "a1559e7c-8dd8-4780-b952-100cc4797da2",
    "user_callsign": "wanyk",
    "control_keys": ["flight"]
  },
  "tid": tid,
  "timestamp": timestamp,
  "method": "cloud_control_auth_request"
};

// 连接成功的处理
client.on('connect', () => {
  console.log("MQTT链接成功");
  // 订阅主题
  client.subscribe(`thing/product/${gatewaySN}/drc/down`,
  {
    "data": {},
    "method": "drc_initial_state_subscribe",
    "seq": 1
  },
  (err)=>{
    if(err){
      console.log("drc/down 订阅失败", err);
    }else{
      console.log("drc/down 订阅成功");
    }
  });
  client.subscribe(`thing/product/${gatewaySN}/drc/up`,
    {
      "data": {
        "result": 0
      },
      "method": "drc_initial_state_subscribe",
      "seq": 1
    },
  (err)=>{
    if(err){
      console.log("drc/up订阅失败", err);
    }else{
      console.log("drc/up订阅成功");
    }
  });
  client.subscribe(`thing/product/${gatewaySN}/drc/up`, (err) => {
    console.error("drc/up订阅失败", err);
})
  client.subscribe('thing/product/+/events', (err) => {
    if (!err) {
      console.log("DRC链路状态Topic订阅成功");
      client.subscribe(`thing/product/${gatewaySN}/services_reply`, (err) => {
        if (!err) {
          console.log("授权结果通知Topic订阅成功");
        // 抢夺飞行控制权-drc
        //   client.publish(`thing/product/${gatewaySN}/services`, JSON.stringify(commandData), { qos: 0 }, (err) => {
        //     if (err) {
        //       console.log("消息发布失败", err);
        //     } else {
        //       console.log("发送授权请求", commandData);
        //     }
        //   });
        } else {
          console.log("授权结果通知Topic订阅失败", err);
        }
      });
    } else {
      console.log("DRC链路状态Topic订阅失败", err);
    }
  });
});
// 抢夺遥控器控制权
const grabControlCommand = () => {
  client.subscribe('thing/product/+/events', (err) => {
    if (!err) {
      console.log("DRC链路状态Topic订阅成功");
      client.subscribe(`thing/product/${gatewaySN}/services_reply`, (err) => {
        if (!err) {
          console.log("授权结果通知Topic订阅成功");
          // 发布消息
          client.publish(`thing/product/${gatewaySN}/services`, JSON.stringify(commandData), { qos: 0 }, (err) => {
            if (err) {
              console.log("消息发布失败", err);
            } else {
              console.log("发送授权请求", commandData);
            }
          });
        } else {
          console.log("授权结果通知Topic订阅失败", err);
        }
      });
    } else {
      console.log("DRC链路状态Topic订阅失败", err);
    }
  });
};
// // 发送控制指令
// const sendControlCommand = (commandData) => {
//   const topic = `thing/product/${gatewaySN}/drc/down`;
//   client.publish(topic, JSON.stringify(commandData), { qos: 0 }, (err) => {
//     if (err) {
//       console.error('Failed to send control command', err);
//     } else {
//       console.log('Control command sent successfully');
//     } 
//   });
// };
// 重置云台
const reset_mode = ref(0) //  {"0":"回中","1":"向下","2":"偏航回中","3":"俯仰向下"}
const payloadCommand = {
  "bid": bid,
	"data": {
		"payload_index": "67-0-0",
		"reset_mode": reset_mode.value
	},
	"tid": tid,
	"timestamp": timestamp,
	"method": "gimbal_reset"
}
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

watch(reset_mode, (newVal) => {
  console.log('reset_mode', newVal);
  payloadCommand.data.reset_mode = Number(newVal)
  sendResetCommand();
});


// 切换相机模式
const cameraMode = ref(0) //  {"0":"拍照","1":"录像","2":"智能低光","3":"全景拍照"}
const cameraModeCommand = {
  "bid": bid,
  "data": {
    "camera_mode": cameraMode.value,
    "payload_index": "67-0-0"

  },
  "tid": tid,
  "timestamp": timestamp,
  "method": "camera_mode_switch"
}
const is_record = ref(true);
const is_photo = ref(false);
const is_low_light = ref(true);
const sendCameraModeCommand = () => {
  const topic = `thing/product/${gatewaySN}/services`;
  console.log('cameraModeCommand', cameraModeCommand);
  client.publish(topic, JSON.stringify(cameraModeCommand), { qos: 0 }, (err) => {
    if (err) {
      ElMessage.error('无法切换相机模式');
      console.error('无法切换相机模式', err);
    } else {
      console.log('切换相机模式成功');
      ElMessage.success('切换相机模式成功');
    } 
  });
};
watch(cameraMode, (newVal) => {
  console.log('cameraMode', newVal);
  const newMode = Number(newVal);
  if(newMode === 0){
    ElMessage.warning('只支持智能低光停止拍照');
    is_record.value = true;
    is_photo.value = false;
    is_low_light.value = true;
  }else if(newMode === 1){
    is_record.value = false;
    is_photo.value = true;
    is_low_light.value = true;
  }else if(newMode === 2){
    is_record.value = true;
    is_photo.value = false;
    is_low_light.value = false;
  }else if(newMode === 3){
    is_record.value = true;
    is_photo.value = false;
    is_low_light.value = true;
  }
  cameraModeCommand.data.camera_mode = newMode
  sendCameraModeCommand();
});


// 开始录像 
const startRecordCommand = {
	"bid": bid,
	"data": {
    "payload_index": "67-0-0"
	},
	"tid": tid,
	"timestamp": timestamp,
	"method": "camera_recording_start"
}
const sendStartRecordCommand = () => {
  const topic = `thing/product/${gatewaySN}/services`;
  client.publish(topic, JSON.stringify(startRecordCommand), { qos: 1 }, (err) => {
    if (err) {
      ElMessage.error('无法开始录像');
      console.error('无法开始录像', err);
    } else {
      console.log('开始录像');
      ElMessage.success('开始录像');
    } 
  });
};

// 停止录像
const stopRecordCommand = {
	"bid": bid,
	"data": {
		"payload_index": "67-0-0"
	},
	"tid": tid,
	"timestamp": timestamp,
	"method": "camera_recording_stop"
}
const sendStopRecordCommand = () => {
  const topic = `thing/product/${gatewaySN}/services`;
  client.publish(topic, JSON.stringify(stopRecordCommand), { qos: 1 }, (err) => {
    if (err) {
      ElMessage.error('无法停止录像');
      console.error('无法停止录像', err);
    } else {
      console.log('录像成功停止');
      ElMessage.success('录像成功停止');
    } 
  });
};

// 开始拍照
const startPhotoCommand = {
  "bid": bid,
  "data": {
    "payload_index": "67-0-0"
  },
  "tid": tid,
  "timestamp": timestamp,
  "method": "camera_photo_take"
}
const sendStartPhotoCommand = () => {
  console.log('正在拍照');
  const topic = `thing/product/${gatewaySN}/services`;
  client.publish(topic, JSON.stringify(startPhotoCommand), { qos: 1 }, (err) => {
    if (err) {
      ElMessage.error('无法开始拍照');
      console.error('无法开始拍照', err);
    } else {
      console.log('开始拍照');
      ElMessage.success('开始拍照');
    } 
  });
};


// 停止拍照
const stopPhotoCommand = {
  "bid": bid,
  "data": {
    "payload_index": "67-0-0"
  },
  "tid": tid,
  "timestamp": timestamp,
  "method": "camera_photo_stop"
}
// 只支持全景拍照
const sendStopPhotoCommand = () => {
  if(cameraMode.value !== 3){
    ElMessage.error('只支持全景拍照模式停止拍照');
    return;
  }
  const topic = `thing/product/${gatewaySN}/services`;
  client.publish(topic, JSON.stringify(stopPhotoCommand), { qos: 1 }, (err) => {
    if (err) {
      ElMessage.error('无法停止拍照');
      console.error('无法停止拍照', err);
    } else {
      console.log('停止拍照');
      ElMessage.success('停止拍照');
    } 
  });
};
const cameraType = ref('zoom'); // {"ir":"红外","wide":"广角","zoom":"变焦"}
const zoomFactor = ref(1);
// 变焦
const zoomCommand = {
  "bid": bid,
  "data": {
    "camera_type": cameraType,
    "payload_index": "67-0-0",
    "zoom_factor": zoomFactor
	},
  "tid": tid,
  "timestamp": timestamp,
  "method": "camera_focal_length_set"
}
const sendZoomCommand = () => {
  const topic = `thing/product/${gatewaySN}/services`;
  client.publish(topic, JSON.stringify(zoomCommand), { qos: 0 }, (err) => {
    if (err) {
      ElMessage.error('无法变焦(请确认焦距是否有效)');
      console.error('无法变焦', err);
    } else {
      console.log('变焦成功');
      ElMessage.success('变焦成功');
    } 
  });
};
onMounted(() => {
  // sendControlCommand({ action: 'start' });
  const topic = `thing/product/${gatewaySN}/drc/up`;
  client.subscribe(topic, (err) => {
    if (!err) {
      console.log(`Subscribed to ${topic}`);
    } else {
      console.error(`Failed to subscribe to ${topic}`, err);
    }
  });
  grabControlCommand()
  client.publish(`thing/product/${gatewaySN}/services`, JSON.stringify(payloadCommand), { qos: 0 }, (err) => {
    if (err) {
      console.log("云台重置请求失败", err);
    } else {
      console.log("发送云台重置请求", payloadCommand);
    }
  });
  client.publish(`thing/product/${gatewaySN}/services`, JSON.stringify(cameraModeCommand), { qos: 0 }, (err) => {
    if (err) {
      console.log("切换相机模式请求失败", err);
    } else {
      console.log("发送切换相机模式请求", cameraModeCommand);
    }
  });
});
// 接收到消息的处理
client.on('message', (topic, message) => {
  console.log(topic, message.toString());
});

// 重连的处理
client.on('reconnect', () => {
  console.log('MQTT重连');
});

// 错误的处理
client.on('error', (err) => {
  console.error('MQTT错误:', err);
});

// 组件卸载时断开MQTT连接
onUnmounted(() => {
  client.end();
});
</script>
<template>
  <div class="infoItem">
      <el-button type="primary" style="width: 240px;" @click="grabControlCommand()">抢夺云台控制权</el-button>
  </div>
  <div class="infoItem">
    <div class="infoName">云台位置</div>
    <el-radio-group v-model="reset_mode" size="small">
      <el-radio-button label="回中" value= '0' />
      <el-radio-button label="向下" value= '1' />
      <el-radio-button label="偏航回中" value= '2' />
      <el-radio-button label="俯仰向下" value= '3' />
    </el-radio-group>
  </div>
  <div class="infoItem">
    <div class="infoName">切换相机模式</div>
    <el-radio-group v-model="cameraMode" size="small">
      <el-radio-button label="拍照" value= '0' />
      <el-radio-button label="录像" value= '1' />
      <el-radio-button label="智能低光" value= '2' />
      <el-radio-button label="全景拍照" value= '3' />
    </el-radio-group>
  </div>
  <div class="infoItem">
      <div class="infoName">录像</div>
      <el-button type="primary" :disabled="is_record" size="small" @click="sendStartRecordCommand">开始录像</el-button>
      <el-button type="primary" :disabled="is_record" size="small" @click="sendStopRecordCommand">停止录像</el-button>
  </div>
  <div class="infoItem">
      <div class="infoName">拍照</div>
      <el-button type="primary" :disabled="is_photo" size="small" @click="sendStartPhotoCommand">开始拍照</el-button>
      <el-button type="primary" :disabled="is_low_light" size="small" @click="sendStopPhotoCommand">停止拍照</el-button>
  </div>
  <div class="infoItem">
    <div class="infoName">变焦</div>
    <el-radio-group v-model="cameraType" size="small">
      <el-radio-button label="红外" value= 'ir' />
      <el-radio-button label="广角" value= 'wide' />
      <el-radio-button label="变焦" value= 'zoom' />
    </el-radio-group>
    <div class="infoName">焦距</div>
    <div v-if="cameraType === 'ir'">
        <el-slider v-model="zoomFactor" style="padding: 10px;" show-input :min="2" :max="20" size="small" />
    </div>
    <div v-else>
        <el-slider v-model="zoomFactor" style="padding: 10px;" show-input :min="2" :max="200" size="small" />
    </div>
    <div class="infoName">
        <el-button type="primary" @click="sendZoomCommand">完成设置</el-button>
    </div>
  </div>
</template>
<style scoped>
.infoItem {
    border-radius: 6px;
    box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
    flex: 1;
    min-width: 50px;
    text-align: left;

}
.infoName{
    font-size: 12px;
    color: white;
    font-weight: bold;
    text-align: left;
    margin: 4px;
    margin-left: 0px;
}
</style>