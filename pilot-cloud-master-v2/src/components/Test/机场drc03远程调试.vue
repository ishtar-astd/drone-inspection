<template>
  <div>
    <div class="infoItem">
      <el-button @click="remoteDebug">debug_mode_open</el-button>
      <el-button @click="remoteDebugExit">debug_mode_close</el-button>
      <el-button @click="droneOn">droneOn</el-button>
      <el-button @click="droneOff">droneOff</el-button>
      <el-button @click="coverOpen">coverOpen</el-button>
      <el-button @click="coverClose">coverClose</el-button>
      <el-button @click="closeLight">closeLight</el-button>
      <el-button @click="openLight">openLight</el-button>
      <el-button @click="chargeClose">关闭充电</el-button>
      <el-button @click="sdrWorkmodeSwitch">增强图传开关</el-button>
      <el-button @click="esimActivate">eSIM 激活</el-button>
      <el-button @click="simSlotSwitch">eSIM 和 SIM 切换</el-button>
      <el-button type="primary" style="width: 240px;" @click="drcTakeOff">一键起飞</el-button>
    </div>
  </div>
</template>

<script setup>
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

const gatewaySN = SN.DOCK2_gateway;

const tid = uuidv4();
const timestamp = () => new Date().getTime(); // 动态获取时间戳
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
    "security_takeoff_height": 35, // 相对(机场)起飞点的高度（ALT），飞行器先升到特定的高度，然后再飞向目标点。 和commander_flight_height谁的值更大就用谁
    "target_height": 50, // 目标点高度（椭球高），使用 WGS84 模型，飞行器到点后默认行为：悬停
    "target_latitude": 28.717515202371395, // 目标点纬度，角度值，南纬是负，北纬是正，精度到小数点后6位
    "target_longitude": 115.81919164512811, // 目标点经度，角度值，东经是正，西经是负，精度到小数点后6位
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
};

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

//退出远程调试模式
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
  )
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
      "imei": "123456789012345", // 示例 IMEI，实际需要替换为真实值
      "device_type": "drone" // "dock" 或 "drone"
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
      "imei": "123456789012345", // 示例 IMEI，实际需要替换为真实值
      "device_type": "drone", // "dock" 或 "drone"
      "sim_slot": 2 // 1: 实体 SIM 卡, 2: eSIM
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