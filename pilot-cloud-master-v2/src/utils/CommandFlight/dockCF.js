import { uuidv4 } from '@/utils/uuid';
import { ipConfig, SN } from '@/types/ip_sn'
import MQTT from 'mqtt';
// MQTT配置信息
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

// 创建MQTT客户端实例
const client = MQTT.connect(`ws://${ipConfig.ip}:8083/mqtt`, options);
const bid = uuidv4();
const tid = uuidv4();
const fly_to_point = uuidv4();
const timestamp = new Date().getTime();
const gatewaySN = SN.M3T_gateway;

// ——————————————————————————events——————————————————————————
// flyto 执行结果事件通知
export function notifyFlyToResult()
{
    const commandData = {
        "method": "fly_to_point_progress"
      };
    client.subscribe(`thing/product/${gatewaySN}/events`, JSON.stringify(commandData), { qos: 0 }, (err) => {
        if (err) {
            console.log("消息获取失败", err);
        } else {
            console.log("flyto 执行结果事件通知", commandData);
        }
    });
}

// 一键起飞结果事件通知
export function notifyTakeOffResult()
{
    const commandData = {
        "method": "takeoff_to_point_progress"
      };
    client.subscribe(`thing/product/${gatewaySN}/events`, JSON.stringify(commandData), { qos: 0 }, (err) => {
        if (err) {
            console.log("消息获取失败", err);
        } else {
            console.log("一键起飞结果事件通知", commandData);
        }
    });
}

// DRC 链路状态通知
export function notifyDrcStatus()
{
    const commandData = {
        "method": "drc_status_notify"
      };
    client.subscribe(`thing/product/${gatewaySN}/events`, JSON.stringify(commandData), { qos: 0 }, (err) => {
        if (err) {
            console.log("消息获取失败", err);
        } else {
            console.log("DRC 链路状态通知", commandData);
        }
    });
}

// Joystick 控制无效原因通知
// Joystick 是一个无人机综合控制功能，若不可用，则无法使用 drone_control 能力，实现手动操控
export function notifyJoystickInvalid()
{
    const commandData = {
        "method": "joystick_invalid_notify"
      };
    client.subscribe(`thing/product/${gatewaySN}/events`, JSON.stringify(commandData), { qos: 0 }, (err) => {
        if (err) {
            console.log("消息获取失败", err);
        } else {
            console.log("Joystick 控制无效原因通知", commandData);
        }
    });
}

// 上报拍照进度
export function reportPhotoProgress()
{
    const commandData = {
        "method": "camera_photo_take_progress"
      };
    client.subscribe(`thing/product/${gatewaySN}/events`, JSON.stringify(commandData), { qos: 0 }, (err) => {
        if (err) {
            console.log("消息获取失败", err);
        } else {
            console.log("上报拍照进度", commandData);
        }
    });
}


// —————————————————————————services—————————————————————————
// 飞行控制权抢夺
export function takeControl()
{
    const commandData = {
        "bid": bid,
        "data": {},
        "tid": tid,
        "timestamp": timestamp,
        "method": "flight_authority_grab"
      };
    const topic = `thing/product/${gatewaySN}/services`;
    console.log('takeControl', commandData);
    client.publish(topic, JSON.stringify(commandData), { qos: 0 }, (err) => {
        if (err) {
            console.error('飞行控制权抢夺失败', err);
        } else {
            console.log('飞行控制权抢夺成功');
        } 
    });
}

// 负载控制权抢夺
export function takePayloadControl(payload_index)
{
    const commandData = {
        "bid": bid,
        "data": {		
          "payload_index": payload_index
        },
        "tid": tid,
        "timestamp": timestamp,
        "method": "payload_authority_grab"
      };
    const topic = `thing/product/${gatewaySN}/services`;
    console.log('takePayloadControl', commandData);
    client.publish(topic, JSON.stringify(commandData), { qos: 0 }, (err) => {
        if (err) {
            console.error('负载控制权抢夺失败', err);
        } else {
            console.log('负载控制权抢夺成功');
        } 
    });
}

// 退出指令飞行控制模式
export function exitCommandFlight()
{
    const commandData = {
        "bid": bid,
        "data": {},
        "tid": tid,
        "timestamp": timestamp,
        "method": "drc_mode_exit"
      };
    const topic = `thing/product/${gatewaySN}/services`;
    console.log('exitCommandFlight', commandData);
    client.publish(topic, JSON.stringify(commandData), { qos: 0 }, (err) => {
        if (err) {
            console.error('退出指令飞行控制模式失败', err);
        } else {
            console.log('退出指令飞行控制模式成功');
        } 
    });
}

// 一键起飞
export function takeOff(flight_id, max_speed, rc_lost_action, rth_altitude, security_takeoff_height, target_height, target_latitude, target_longitude, commander_mode_lost_action, commander_flight_height, flight_safety_advance_check)
{
    const commandData = {
      "flight_id": flight_id,
      "max_speed": max_speed,
      "rc_lost_action": rc_lost_action,
      "rth_altitude": rth_altitude,
      "security_takeoff_height": security_takeoff_height,
      "target_height": target_height,
      "target_latitude": target_latitude,
      "target_longitude": target_longitude,
      "commander_mode_lost_action": commander_mode_lost_action,
      "commander_flight_height": commander_flight_height,
      "flight_safety_advance_check": flight_safety_advance_check
      };
    const topic = `thing/product/${gatewaySN}/services`;
    console.log('takeOff', commandData);
    client.publish(topic, JSON.stringify(commandData), { qos: 0 }, (err) => {
        if (err) {
            console.error('一键起飞失败', err);
        } else {
            console.log('一键起飞成功');
        } 
    });
}

// flyto 飞向目标点
// 特别说明：飞行器有最低飞行高度(20m)安全保障机制，如果飞行器相对起飞点高度低于20m，会先上升到20m
export function flyTo(max_speed, longitude, latitude, height)
{
    const commandData = {
     "bid": bid,
    "data": {
      "fly_to_id": fly_to_point,
      "max_speed": max_speed,
      "points": [
        {
          "height": height,
          "latitude": latitude,
          "longitude": longitude
        }
      ]
    },
    "tid": tid,
    "timestamp": timestamp,
    "method": "fly_to_point"
      };
    const topic = `thing/product/${gatewaySN}/services`;
    console.log('flyTo', commandData);
    client.publish(topic, JSON.stringify(commandData), { qos: 0 }, (err) => {
        if (err) {
            console.error('flyto 飞向目标点失败', err);
        } else {
            console.log('flyto 飞向目标点成功');
        } 
    });
}

// 结束 flyto 飞向目标点任务
export function stopFlyTo()
{
    const commandData = {
        "bid": bid,
        "data": {},
        "tid": tid,
        "timestamp": timestamp,
        "method": "fly_to_point_stop"
      };
    const topic = `thing/product/${gatewaySN}/services`;
    console.log('stopFlyTo', commandData);
    client.publish(topic, JSON.stringify(commandData), { qos: 0 }, (err) => {
        if (err) {
            console.error('结束 flyto 飞向目标点任务失败', err);
        } else {
            console.log('结束 flyto 飞向目标点任务成功');
        } 
    });
}

// 更新 flyto 目标点
// 「一键起飞」或「flyto 飞向目标点」的过程中，可以通过该命令快速更新目标点
export function updateFlyToPoint(max_speed,longitude, latitude, height)
{
    const commandData = {
        "bid": bid,
        "data": {
          "max_speed": max_speed,
          "points": [
            {
              "height": height,
              "latitude": latitude,
              "longitude": longitude
            }
          ]
        },
        "tid": tid,
        "timestamp": timestamp,
        "method": "fly_to_point_update"
      };
    const topic = `thing/product/${gatewaySN}/services`;
    console.log('updateFlyToPoint', commandData);
    client.publish(topic, JSON.stringify(commandData), { qos: 0 }, (err) => {
        if (err) {
            console.error('更新 flyto 目标点失败', err);
        } else {
            console.log('更新 flyto 目标点成功');
        } 
    });
}

// 负载控制-框选变焦
export function zoomIn(camera_type, height, isLocked, payload_index, width, x, y)
{
    const commandData = {
        "bid": bid,
        "data": {
          "camera_type": camera_type,
          "locked": isLocked,
          "payload_index": payload_index,
          "width":width,
          "height": height,
          "x": x,
          "y": y
        },
        "tid": tid,
        "timestamp": timestamp,
        "method": "camera_frame_zoom"
      };
    const topic = `thing/product/${gatewaySN}/services`;
    console.log('zoomIn', commandData);
    client.publish(topic, JSON.stringify(commandData), { qos: 0 }, (err) => {
        if (err) {
            console.error('负载控制-框选变焦失败', err);
        } else {
            console.log('负载控制-框选变焦成功');
        } 
    });
}

// 负载控制—照片存储设置
export function setPhotoStorage(payload_index, photo_storage_settings)
{
    const commandData = {
        "bid": bid,
        "data": {
          "payload_index": payload_index,
          "photo_storage_settings": photo_storage_settings // 如下注释形式
          // [
          //   "current",
          //   "wide",
          //   "zoom",
          //   "ir"
          // ]
        },
        "tid": tid,
        "timestamp": timestamp,
        "method": "photo_storage_set"
      };
    const topic = `thing/product/${gatewaySN}/services`;
    console.log('setPhotoStorage', commandData);
    client.publish(topic, JSON.stringify(commandData), { qos: 0 }, (err) => {
        if (err) {
            console.error('负载控制—照片存储设置失败', err);
        } else {
            console.log('负载控制—照片存储设置成功');
        } 
    });
}

// ————————————DRC—————————————
// DRC-飞行控制
// 进入指令飞行模式后允许通过该指令控制飞行器航行方向与速度，发送的频率需要保持在5-10hz以内让设备能够比较精准的控制速度变化与方向。
export function flightControl(seq,x,y,h,w){
  const commandData = {
    "data": {
      "seq": seq,
      "x": x,
      "y": y,
      "h": h,
      "w": w
    },
    "timestamp": timestamp,
    "method": "drone_control"
  }
  const topic = `thing/product/${gatewaySN}/drc/down`;
  console.log('flightControl', commandData);
  client.publish(topic, JSON.stringify(commandData), { qos: 0 }, (err) => {
    if (err) {
      console.error('飞行控制失败', err);
    } else {
      console.log('飞行控制成功');
    } 
  });
}

// DRC-飞行器急停
export function emergencyStop(){
  const commandData = {
    "data": {},
    "method": "drone_emergency_stop"
  }
  const topic = `thing/product/${gatewaySN}/drc/down`;
  console.log('emergencyStop', commandData);
  client.publish(topic, JSON.stringify(commandData), { qos: 0 }, (err) => {
    if (err) {
      console.error('飞行器急停失败', err);
    } else {
      console.log('飞行器急停成功');
    } 
  });
}

// DRC-高频 osd 信息上报
export function highFreqOsdReport(){
  const commandData = {
    "method": "high_freq_osd_report"
  }
  const topic = `thing/product/${gatewaySN}/drc/up`;
  console.log('highFreqOsdReport', commandData);
  client.publish(topic, JSON.stringify(commandData), { qos: 0 }, (err) => {
    if (err) {
      console.error('高频 osd 信息上报失败', err);
    } else {
      console.log('高频 osd 信息上报成功');
    } 
  });
}