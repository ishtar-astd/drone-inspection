<template>
  <div class="debugging-container">
    <div class="button-grid">
      <a-button
        v-for="({ commandName, command }, index) in buttonCommands"
        :key="index"
        type="primary"
        :disabled="isDisabled(command)"
        @click="sendCommand(command)"
        class="debug-button">
        {{ commandName }}
      </a-button>
    </div>
  </div>
</template>

<script setup>
import { reactive } from 'vue';
import MQTT from 'mqtt';
import { uuidv4 } from '@/utils/uuid';
import { ipConfig, SN } from '@/types/ip_sn';
import { ElMessage } from 'element-plus';

// 定义所有按钮的命令文本
const buttonCommands = [
  {commandName:'调试模式开启',command:'remoteDebug'},
  {commandName:'调试模式关闭',command:'remoteDebugExit'},
  {commandName:'补光灯开启',command:'openLight'},
  {commandName:'补光灯关闭',command:'closeLight'},
  {commandName:'机场重启',command:'airportReboot'},
  {commandName:'飞行器开机',command:'droneOn'},
  {commandName:'飞行器关机',command:'droneOff'},
  {commandName:'打开舱盖',command:'coverOpen'},
  {commandName:'关闭舱盖',command:'coverClose'},
  {commandName:'推杆展开',command:'pushRodOpen'},
  {commandName:'推杆闭合',command:'pushRodClose'},
  {commandName:'充电打开',command:''},
  {commandName:'充电关闭',command:'chargeClose'},
  {commandName:'一键排障自检',command:'fixedWingCheck'},
  {commandName:'eSIM激活',command:'esimActivate'},
  {commandName:'4G图传功能开启',command:'sdrWorkmodeSwitch'},
  {commandName:'eSIM切换SIM',command:'simSlotSwitch'},
  {commandName:'4G图传功能关闭',command:'sdrWorkmodeSwitch'}
];

const sendCommand = (commandName) => {
  // 直接访问当前作用域中的函数
  const commandFunction = {
    remoteDebug,
    remoteDebugExit,
    coverOpen,
    coverClose,
    droneOn,
    droneOff,
    openLight,
    closeLight,
    airportReboot,
    pushRodOpen,
    pushRodClose,
    chargeOpen,
    fixedWingCheck,
    chargeClose,
    sdrWorkmodeSwitch,
    esimActivate,
    simSlotSwitch
  }[commandName];
  if (typeof commandFunction === 'function') {
    // 如果找到了对应的方法，并且它是一个函数，则调用它
    commandFunction();
    console.log(`指令发送成功: ${commandName}`)
    ElMessage.success("指令发送成功")
    disableOppositeButtons(commandName)
  } else {
    // 如果没有找到对应的方法，提示错误
    ElMessage.error(`未找到指令: ${commandName}`)
    console.error(`未找到指令: ${commandName}`)
  }
};

// 存储每个按钮的禁用状态和禁用时间
const disabledButtons = reactive({});

// 禁用相反逻辑的按钮 3 秒
const disableOppositeButtons = (command) => {
  const oppositeCommands = {
    '调试模式开启': '调试模式关闭',
    '调试模式关闭': '调试模式开启',
    '补光灯开启': '补光灯关闭',
    '补光灯关闭': '补光灯开启',
    '飞行器开机': '飞行器关机',
    '飞行器关机': '飞行器开机',
    '4G图传功能开启': '4G图传功能关闭',
    '4G图传功能关闭': '4G图传功能开启'
  };

  const oppositeCommand = oppositeCommands[command];
  // 监控osd的Reslut是否ok，否则禁用按钮
  if (oppositeCommand) {
    disabledButtons[oppositeCommand] = Date.now();
    setTimeout(() => {
      delete disabledButtons[oppositeCommand];
    }, 3000);
  }
};

// 判断按钮是否禁用
const isDisabled = (command) => {
  const disabledTime = disabledButtons[command];
  return disabledTime && Date.now() - disabledTime < 3000;
};

// MQTT 配置信息
const options = {
  username: (import.meta.env.LOCAL_MQTT_USERNAME || ''),
  password: (import.meta.env.LOCAL_MQTT_PASSWORD || ''),
  clientId: 'mqttx_bc1cf992',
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

const gatewaySN = SN.DOCK2_gateway;

// 打开远程调试模式
const remoteDebug = () => {
  const remoteDebugMessage = {
    "data": {},
    "method": "debug_mode_open"
  };
  client.publish(
    `thing/product/${gatewaySN}/services`,
    JSON.stringify(remoteDebugMessage),
    { qos: 0 },
    (err) => {
      if (err) {
        console.error("远程调试请求发送失败", err);
      } else {
        console.log("远程调试请求发送成功", remoteDebugMessage);
      }
    }
  );
};

// 退出远程调试模式
const remoteDebugExit = () => {
  const remoteDebugExitMessage = {
    "data": {},
    "method": "debug_mode_close"
  };
  client.publish(
    `thing/product/${gatewaySN}/services`,
    JSON.stringify(remoteDebugExitMessage),
    { qos: 0 },
    (err) => {
      if (err) {
        console.error("退出远程调试请求发送失败", err);
      } else {
        console.log("退出远程调试请求发送成功", remoteDebugExitMessage);
      }
    }
  );
};   

// 打开舱盖
const coverOpen = () => {
  const coverOpenMessage = {
    "bid": bid,
    "data": {},
    "method": "cover_open"
  };
  client.publish(
    `thing/product/${gatewaySN}/services`,
    JSON.stringify(coverOpenMessage),
    { qos: 0 },
    (err) => {
      if (err) {
        console.error("打开舱盖失败", err);
      } else {
        console.log("打开舱盖请求发送成功", coverOpenMessage);
      }
    }
  );
};

// 关闭舱盖
const coverClose = () => {
  const coverCloseMessage = {
    "bid": bid,
    "data": {},
    "method": "cover_close"
  };
  client.publish(
    `thing/product/${gatewaySN}/services`,
    JSON.stringify(coverCloseMessage),
    { qos: 0 },
    (err) => {
      if (err) {
        console.error("关闭舱盖失败", err);
      } else {
        console.log("关闭舱盖请求发送成功", coverCloseMessage);
      }
    }
  );
};

// 无人机开机
const droneOn = () => {
  const droneOnMessage = {
    "bid": bid,
    "data": {},
    "method": "drone_open"
  };
  client.publish(
    `thing/product/${gatewaySN}/services`,
    JSON.stringify(droneOnMessage),
    { qos: 0 },
    (err) => {
      if (err) {
        console.error("无人机开机请求发送失败", err);
      } else {
        console.log("无人机开机请求发送成功", droneOnMessage);
      }
    }
  );  
};

// 无人机关机
const droneOff = () => {
  const droneOffMessage = {
    "bid": bid,
    "data": {},
    "method": "drone_close"
  };
  client.publish(
    `thing/product/${gatewaySN}/services`,
    JSON.stringify(droneOffMessage),
    { qos: 0 },
    (err) => {
      if (err) {
        console.error("无人机关机请求发送失败", err);
      } else {
        console.log("无人机关机请求发送成功", droneOffMessage);
      }
    }
  );
};

// 打开补光灯
const openLight = () => {
  const openLightMessage = {
    "bid": bid,
    "data": {},
    "method": "supplement_light_open"
  };
  client.publish(
    `thing/product/${gatewaySN}/services`,
    JSON.stringify(openLightMessage),
    { qos: 0 },
    (err) => {
      if (err) {
        console.error("打开补光灯请求发送失败", err);
      } else {
        console.log("打开补光灯请求发送成功", openLightMessage);
      }
    }
  );
};

// 关闭补光灯
const closeLight = () => {
  const closeLightMessage = {
    "bid": bid,
    "data": {},
    "method": "supplement_light_close"
  };
  client.publish(
    `thing/product/${gatewaySN}/services`,
    JSON.stringify(closeLightMessage),
    { qos: 0 },
    (err) => {
      if (err) {
        console.error("关闭补光灯请求发送失败", err);
      } else {
        console.log("关闭补光灯请求发送成功", closeLightMessage);
      }
    }
  );
};

// 关闭充电
const chargeClose = () => {
  const chargeCloseMessage = {
    "bid": bid,
    "data": {},
    "method": "charge_close"
  };
  client.publish(
    `thing/product/${gatewaySN}/services`,
    JSON.stringify(chargeCloseMessage),
    { qos: 0 },
    (err) => {
      if (err) {
        console.error("关闭充电请求发送失败", err);
      } else {
        console.log("关闭充电请求发送成功", chargeCloseMessage);
      }
    }
  );
};

// 增强图传开关
const sdrWorkmodeSwitch = () => {
  const sdrWorkmodeSwitchMessage = {
    "bid": bid,
    "data": {
      "link_workmode": 1 // 0: 仅使用 SDR, 1: 4G 增强模式
    },
    "method": "sdr_workmode_switch"
  };
  client.publish(
    `thing/product/${gatewaySN}/services`,
    JSON.stringify(sdrWorkmodeSwitchMessage),
    { qos: 0 },
    (err) => {
      if (err) {
        console.error("增强图传开关请求发送失败", err);
      } else {
        console.log("增强图传开关请求发送成功", sdrWorkmodeSwitchMessage);
      }
    }
  );
};

// eSIM 激活
const esimActivate = () => {
  const esimActivateMessage = {
    "bid": bid,
    "data": {
      "imei": (import.meta.env.VITE_DEVICE_IMEI || ''), // 示例 IMEI，实际需要替换为真实值
      "device_type": "dock" // "dock" 或 "drone"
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

// 机场重启
const airportReboot = () => {
  const airportRebootMessage = {
    "bid": bid,
    "data": {},
    "method": "airport_reboot"
  };
  client.publish(
    `thing/product/${gatewaySN}/services`,
    JSON.stringify(airportRebootMessage),
    { qos: 0 },
    (err) => {
      if (err) {
        console.error("机场重启请求发送失败", err);
      } else {
        console.log("机场重启请求发送成功", airportRebootMessage);
      }
    }
  );
};

// 推杆展开
const pushRodOpen = () => {
  const pushRodOpenMessage = {
    "bid": bid,
    "data": {},
    "method": "push_rod_open"
  };
  client.publish(
    `thing/product/${gatewaySN}/services`,
    JSON.stringify(pushRodOpenMessage),
    { qos: 0 },
    (err) => {
      if (err) {
        console.error("推杆展开请求发送失败", err);
      } else {
        console.log("推杆展开请求发送成功", pushRodOpenMessage);
      }
    }
  );
};

// 推杆闭合
const pushRodClose = () => {
  const pushRodCloseMessage = {
    "bid": bid,
    "data": {},
    "method": "push_rod_close"
  };
  client.publish(
    `thing/product/${gatewaySN}/services`,
    JSON.stringify(pushRodCloseMessage),
    { qos: 0 },
    (err) => {
      if (err) {
        console.error("推杆闭合请求发送失败", err);
      } else {
        console.log("推杆闭合请求发送成功", pushRodCloseMessage);
      }
    }
  );
};

// 一键排障自检
const fixedWingCheck = () => {
  const fixedWingCheckMessage = {
    "bid": bid,
    "data": {},
    "method": "fixed_wing_check"
  };
  client.publish(
    `thing/product/${gatewaySN}/services`,
    JSON.stringify(fixedWingCheckMessage),
    { qos: 0 },
    (err) => {
      if (err) {
        console.error("一键排障自检请求发送失败", err);
      } else {
        console.log("一键排障自检请求发送成功", fixedWingCheckMessage);
      }
    }
  );
};

// 充电打开
const chargeOpen = () => {
  const chargeOpenMessage = {
    "bid": bid,
    "data": {},
    "method": "charge_open"
  };
  client.publish(
    `thing/product/${gatewaySN}/services`,
    JSON.stringify(chargeOpenMessage),
    { qos: 0 },
    (err) => {
      if (err) {
        console.error("打开充电请求发送失败", err);
      } else {
        console.log("打开充电请求发送成功", chargeOpenMessage);
      }
    }
  );
};

// 订阅事件主题
const subscribeEvents = () => {
  const eventTopic = `thing/product/${gatewaySN}/events`;
  const eventReplyTopic = `thing/product/${gatewaySN}/events_reply`;

  client.subscribe(eventTopic, (err) => {
    if (err) {
      console.error("订阅事件主题失败", err);
    } else {
      console.log("成功订阅事件主题", eventTopic);
    }
  });

  client.subscribe(eventReplyTopic, (err) => {
    if (err) {
      console.error("订阅事件回复主题失败", err);
    } else {
      console.log("成功订阅事件回复主题", eventReplyTopic);
    }
  });

  // 监听消息
  client.on("message", (topic, message) => {
    const msg = JSON.parse(message.toString());
    console.log(`收到消息：主题=${topic}, 内容=${JSON.stringify(msg)}`);

    // 根据方法名处理不同的事件
    switch (msg.method) {
      case "cover_force_close":
        console.log("强制关舱盖进度：", msg.data.output);
        break;
      case "simSlotSwitch":
        console.log("eSIM 和 SIM 切换进度更新：", msg.data.output);
        break;
      case "sim_slot_switch":
        console.log("eSIM 和 SIM 切换结果：", msg.data);
        break;
      case "drone_close":
        console.log("飞行器关机进度：", msg.data.output);
        break;
      case "device_reboot":
        console.log("机场重启进度：", msg.data.output);
        break;
      case "cover_close":
        console.log("关闭舱盖进度：", msg.data.output);
        break;
      case "cover_open":
        console.log("打开舱盖进度：", msg.data.output);
        break;
      case "charge_open":
        console.log("打开充电进度：", msg.data.output);
        break;
      case "charge_close":
        console.log("关闭充电进度：", msg.data.output);
        break;
      case "drone_format":
        console.log("飞行器数据格式化进度：", msg.data.output);
        break;
      case "device_format":
        console.log("机场数据格式化进度：", msg.data.output);
        break;
      case "esim_activate":
        console.log("eSIM 激活进度：", msg.data.output);
        break;
      case "esim_operator_switch":
        console.log("eSIM 的运营商切换进度：", msg.data.output);
        break;
      default:
        console.log("未知方法的消息：", msg.method);
    }
  });
};

// 初始化订阅
subscribeEvents();
</script>

<style scoped>
.debugging-container {
  width: 100%;
  height: 100%;
  max-height: 300px;
  overflow-y: auto;
  padding: 10px;
  box-sizing: border-box;
}

.button-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 8px;
}

.debug-button {
  background-color: #2778cf;
  color: white;
  border: none;
  border-radius: 4px;
  padding: 8px 12px;
  font-size: 12px;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
  transition: all 0.3s ease;
}

.debug-button:hover {
  background-color: #1c5da8;
}

.debug-button:disabled {
  background-color: #8c8c8c;
  cursor: not-allowed;
}

/* 滚动条样式 */
.debugging-container::-webkit-scrollbar {
  width: 4px;
}

.debugging-container::-webkit-scrollbar-track {
  background: rgba(0, 0, 0, 0.2);
  border-radius: 2px;
}

.debugging-container::-webkit-scrollbar-thumb {
  background: #00c4ff;
  border-radius: 2px;
}
</style>