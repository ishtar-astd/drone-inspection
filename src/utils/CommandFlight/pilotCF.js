import { uuidv4 } from '@/utils/uuid'
import { ipConfig, SN } from '@/types/ip_sn'
import MQTT from 'mqtt'
import { ElMessage } from 'element-plus'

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
const timestamp = new Date().getTime();
const gatewaySN = SN.M3T_gateway;

// 释放云端控制-控制权请求
export function grabPilotPayloadControl()
{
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
    client.publish(`thing/product/${gatewaySN}/services`, JSON.stringify(commandData), { qos: 0 }, (err) => {
        if (err) {
            console.log("消息发布失败", err);
        } else {
            console.log("发送授权请求", commandData);
        }
    });
}

// 进入指令控制模式
export function enterCommandControlMode()
{
    const commandData = {
        "bid": bid,
        "data": {
            "hsi_frequency": 0,
            "mqtt_broker": {
                "address": "ws://127.0.0.1:8083/mqtt",
                "client_id": (import.meta.env.VITE_SN_M3T_GATEWAY || ''),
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
    client.publish(`thing/product/${gatewaySN}/services`, JSON.stringify(commandData), { qos: 0 }, (err) => {
        if (err) {
            console.log("消息发布失败", err);
        } else {
            console.log("进入指令控制模式", commandData);
        }
    });
}

// 负载控制—切换相机模式
// {"0":"拍照","1":"录像","2":"智能低光","3":"全景拍照"}
export function switchCameraMode(cameraMode,payload_index)
{
    const commandData = {
        "bid": bid,
        "data": {
            "camera_mode": cameraMode,
            "payload_index": payload_index
        },
        "tid": tid,
        "timestamp": timestamp,
        "method": "camera_mode_switch"
    }
    client.publish(`thing/product/${gatewaySN}/services`, JSON.stringify(commandData), { qos: 0 }, (err) => {
        if (err) {
            console.log("消息发布失败", err);
        } else {
            console.log("负载控制—切换相机模式", commandData);
        }
    });
}

// 负载控制—开始录像
export function startRecord(payload_index)
{
    const commandData = {
        "bid": bid,
        "data": {
            "payload_index": payload_index
        },
        "tid": tid,
        "timestamp": timestamp,
        "method": "camera_recording_start"
    }
    client.publish(`thing/product/${gatewaySN}/services`, JSON.stringify(commandData), { qos: 0 }, (err) => {
        if (err) {
            console.log("消息发布失败", err);
        } else {
            console.log("负载控制—开始录像", commandData);
            ElMessage.success('开始录像');
        }
    });
}

// 负载控制—停止录像
export function stopRecord(payload_index)
{
    const commandData = {
        "bid": bid,
        "data": {
            "payload_index": payload_index
        },
        "tid": tid,
        "timestamp": timestamp,
        "method": "camera_recording_stop"
    }
    client.publish(`thing/product/${gatewaySN}/services`, JSON.stringify(commandData), { qos: 0 }, (err) => {
        if (err) {
            console.log("消息发布失败", err);
        } else {
            console.log("负载控制—停止录像", commandData);
            ElMessage.success('停止录像');
        }
    });
}

// 负载控制—开始拍照
export function startPhoto(payload_index)
{
    const commandData = {
        "bid": bid,
        "data": {
            "payload_index": payload_index
        },
        "tid": tid,
        "timestamp": timestamp,
        "method": "camera_photo_take"
    }
    client.publish(`thing/product/${gatewaySN}/services`, JSON.stringify(commandData), { qos: 0 }, (err) => {
        if (err) {
            console.log("消息发布失败", err);
        } else {
            console.log("负载控制—开始拍照", commandData);
            ElMessage.success('开始拍照');
        }
    });
}

// 负载控制—停止拍照
export function stopPhoto(payload_index)
{
    const commandData = {
        "bid": bid,
        "data": {
            "payload_index": payload_index
        },
        "tid": tid,
        "timestamp": timestamp,
        "method": "camera_photo_stop"
    }
    client.publish(`thing/product/${gatewaySN}/services`, JSON.stringify(commandData), { qos: 0 }, (err) => {
        if (err) {
            console.log("消息发布失败", err);
        } else {
            console.log("负载控制—停止拍照", commandData);
            ElMessage.success('停止拍照');
        }
    });
}

// 负载控制—画面拖动控制
export function dragControl(isLocked,payload_index,pitch_speed,yaw_speed)
{
    const commandData = {
        "bid": bid,
        "data": {
            "locked": isLocked,
            "payload_index": payload_index,
            "pitch_speed": pitch_speed,
            "yaw_speed": yaw_speed // 不锁机头时才生效
        },
        "tid": tid,
        "timestamp": timestamp,
        "method": "camera_screen_drag"
    }
    client.publish(`thing/product/${gatewaySN}/services`, JSON.stringify(commandData), { qos: 0 }, (err) => {
        if (err) {
            console.log("消息发布失败", err);
        } else {
            console.log("负载控制—画面拖动控制", commandData);
            ElMessage.success('俯仰角移动速度：'+pitch_speed+'度/秒，偏航角移动速度：'+yaw_speed +'度/秒');
        }
    });

}

// 负载控制—双击成为 AIM
// 双击 aim 功能为在相机镜头的视野范围内，双击镜头中的目标点，该目标点将成为镜头视野的中心
// 目标坐标 x，以镜头的左上角为坐标中心点，水平方向为 x 轴，垂直方向为 y 轴，{"max":1,"min":0}
// 325003
export function doubleClickAIM(camera_type,isLocked,payload_index,x,y){
    const commandData = {
        "bid": bid,
        "data": {
            "camera_type": camera_type,// {"ir":"红外","wide":"广角","zoom":"变焦"}
            "locked": isLocked,// 	{"false":"仅云台转，机身不转","true":"锁定机头，云台和机身一起转"}
            "payload_index": payload_index,
            "x": x,
            "y": y
        },
        "tid": tid,
        "timestamp": timestamp,
        "method": "camera_aim"
    }
    client.publish(`thing/product/${gatewaySN}/services`, JSON.stringify(commandData), { qos: 0 }, (err) => {
        if (err) {
            console.log("消息发布失败", err);
        } else {
            console.log("负载控制—双击成为 AIM", commandData);
            ElMessage.success('双击成为 AIM');
        }
    });
}

// 负载控制—变焦
export function zoomControl(payload_index,camera_type,zoom_factor){
    const commandData = {
        "bid": bid,
        "data": {
            "camera_type": camera_type,// {"ir":"红外","wide":"广角","zoom":"变焦"}
            "payload_index": payload_index,
            "zoom_factor":zoom_factor // 变焦倍数，变焦倍数，可见光是2-200，红外是2-20
        },
        "tid": tid,
        "timestamp": timestamp,
        "method": "camera_focal_length_set"
    }
    client.publish(`thing/product/${gatewaySN}/services`, JSON.stringify(commandData), { qos: 0 }, (err) => {
        if (err) {
            console.log("消息发布失败", err);
        } else {
            console.log("负载控制—变焦", commandData);
            ElMessage.success('变焦倍数：'+zoom_factor);
        }
    });
}

// 负载控制—重置云台
export function resetPilotPayloadControl(resetMode,payload_index){
    const payloadCommand = {
        "bid": bid,
        "data": {
            "payload_index": payload_index,
            "reset_mode": resetMode // {"0":"回中","1":"向下","2":"偏航回中","3":"俯仰向下"}
        },
        "tid": tid,
        "timestamp": timestamp,
        "method": "gimbal_reset"
    }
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
}

// 负载控制—Look At
// 325003
export function lookAtControl(height,isLocked,lon,lat,payload_index){
    const commandData = {
        "bid": bid,
        "data": {
            "height": height, // {"max":10000,"min":2,"step":0.1,"unit_name":"米 / m"}
            "locked": isLocked,
            "longitude": lon,
            "latitude": lat,
            "payload_index": payload_index
        },
        "tid": tid,
        "timestamp": timestamp,
        "method": "camera_look_at"
    }
    client.publish(`thing/product/${gatewaySN}/services`, JSON.stringify(commandData), { qos: 0 }, (err) => {
        if (err) {
            console.log("消息发布失败", err);
        } else {
            console.log("负载控制—Look At", commandData);
            ElMessage.success('Look At');
        }
    });
}

// 负载控制—分屏
// 325003
export function splitScreenControl(payload_index,enable){
    const commandData = {
        "bid": bid,
        "data": {
            "enable": enable, // {"false":"关闭","true":"打开"}
            "payload_index": payload_index
        },
        "tid": tid,
        "timestamp": timestamp,
        "method": "camera_screen_split"
    }
    client.publish(`thing/product/${gatewaySN}/services`, JSON.stringify(commandData), { qos: 0 }, (err) => {
        if (err) {
            console.log("消息发布失败", err);
        } else {
            console.log("负载控制—分屏", commandData);
            ElMessage.success('分屏');
        }
    });
}

// 负载控制—红外测温区域设置
// 325003
export function setInfraredTemperatureArea(payload_index,x,y,width,height){
    const commandData = {
        "bid": bid,
        "data": {
            "payload_index": payload_index,
            "width": width,// 四个测温区域参数{"max":1,"min":"","step":"","unit_name":null}
            "height": height,
            "x": x,
            "y": y
        },
        "tid": tid,
        "timestamp": timestamp,
        "method": "ir_metering_area_set"
    }
    client.publish(`thing/product/${gatewaySN}/services`, JSON.stringify(commandData), { qos: 0 }, (err) => {
        if (err) {
            console.log("消息发布失败", err);
        } else {
            console.log("负载控制—红外测温区域设置", commandData);
            ElMessage.success('红外测温区域设置');
        }
    });
}

// 负载控制—红外测温点设置
// 325003
export function setInfraredTemperaturePoint(payload_index,x,y){
    const commandData = {
        "bid": bid,
        "data": {
            "payload_index": payload_index,
            "x": x,
            "y": y
        },
        "tid": tid,
        "timestamp": timestamp,
        "method": "ir_metering_point_set"
    }
    client.publish(`thing/product/${gatewaySN}/services`, JSON.stringify(commandData), { qos: 0 }, (err) => {
        if (err) {
            console.log("消息发布失败", err);
        } else {
            console.log("负载控制—红外测温点设置", commandData);
            ElMessage.success('红外测温点设置');
        }
    });
}

// 负载控制—红外测温模式设置
// 325003
export function setInfraredTemperatureMode(payload_index,mode){
    const commandData = {
        "bid": bid,
        "data": {
            "mode": mode,// {"0":"关闭测温","1":"点测温","2":"区域测温"}
            "payload_index": payload_index
        },
        "tid": tid,
        "timestamp": timestamp,
        "method": "ir_metering_mode_set"
    }
    client.publish(`thing/product/${gatewaySN}/services`, JSON.stringify(commandData), { qos: 0 }, (err) => {
        if (err) {
            console.log("消息发布失败", err);
        } else {
            console.log("负载控制—红外测温模式设置", commandData);
            ElMessage.success('红外测温模式设置');
        }
    });
}

// 负载控制—点对焦
export function pointFocus(payload_index,camera_type,x,y){
    const commandData = {
        "bid": bid,
        "data": {
            "camera_type": camera_type,// {"ir":"红外","wide":"广角","zoom":"变焦"}
            "payload_index": payload_index,
            "x": x,
            "y": y
        },
        "tid": tid,
        "timestamp": timestamp,
        "method": "camera_point_focus_action"
    }
    client.publish(`thing/product/${gatewaySN}/services`, JSON.stringify(commandData), { qos: 0 }, (err) => {
        if (err) {
            console.log("消息发布失败", err);
        } else {
            console.log("负载控制—点对焦", commandData);
            ElMessage.success('点对焦');
        }
    });
}

// 负载控制—相机对焦值设置
// 325003
export function setCameraFocusValue(payload_index,camera_type,focus_value){
    const commandData = {
        "bid": bid,
        "data": {
            "camera_type": camera_type,// {"wide":"广角","zoom":"变焦"}
            "focus_value": focus_value,
            "payload_index": payload_index
        },
        "tid": tid,
        "timestamp": timestamp,
        "method": "camera_focus_value_set"
    }
    client.publish(`thing/product/${gatewaySN}/services`, JSON.stringify(commandData), { qos: 0 }, (err) => {
        if (err) {
            console.log("消息发布失败", err);
        } else {
            console.log("负载控制—相机对焦值设置", commandData);
            ElMessage.success('相机对焦值设置');
        }
    });
}

// 负载控制—相机对焦模式设置
// 325003
export function setCameraFocusMode(payload_index,camera_type,focus_mode){
    const commandData = {
        "bid": bid,
        "data": {
            "camera_type": camera_type,// {"wide":"广角","zoom":"变焦"}
            "focus_mode": focus_mode,// {"0":"MF","1":"AFS","2":"AFC"}
            "payload_index": payload_index
        },
        "tid": tid,
        "timestamp": timestamp,
        "method": "camera_focus_mode_set"
    }
    client.publish(`thing/product/${gatewaySN}/services`, JSON.stringify(commandData), { qos: 0 }, (err) => {
        if (err) {
            console.log("消息发布失败", err);
        } else {
            console.log("负载控制—相机对焦模式设置", commandData);
            ElMessage.success('相机对焦模式设置');
        }
    });
}

// 负载控制—相机曝光值调节
export function setCameraExposureValue(payload_index,camera_type,exposure_value){
    const commandData = {
        "bid": bid,
        "data": {
            "camera_type": camera_type,// {"wide":"广角","zoom":"变焦"}
            "exposure_value": exposure_value,// {"1":"-5.0EV","2":"-4.7EV","3":"-4.3EV","4":"-4.0EV","5":"-3.7EV","6":"-3.3EV","7":"-3.0EV","8":"-2.7EV","9":"-2.3EV","10":"-2.0EV","11":"-1.7EV","12":"-1.3EV","13":"-1.0EV","14":"-0.7EV","15":"-0.3EV","16":"0EV","17":"0.3EV","18":"0.7EV","19":"1.0EV","20":"1.3EV","21":"1.7EV","22":"2.0EV","23":"2.3EV","24":"2.7EV","25":"3.0EV","26":"3.3EV","27":"3.7EV","28":"4.0EV","29":"4.3EV","30":"4.7EV","31":"5.0EV","255":"FIXED"}	
            "payload_index": payload_index
        },
        "tid": tid,
        "timestamp": timestamp,
        "method": "camera_exposure_set"
    }
    client.publish(`thing/product/${gatewaySN}/services`, JSON.stringify(commandData), { qos: 0 }, (err) => {
        if (err) {
            console.log("消息发布失败", err);
        } else {
            console.log("负载控制—相机曝光值调节", commandData);
            ElMessage.success('相机曝光值调节');
        }
    });
}

// 负载控制—相机曝光模式设置
export function setCameraExposureMode(payload_index,camera_type,exposure_mode){
    const commandData = {
        "bid": bid,
        "data": {
            "camera_type": camera_type,// {"wide":"广角","zoom":"变焦"}
            "exposure_mode": exposure_mode,// {"1":"自动","2":"快门优先曝光","3":"光圈优先曝光","4":"手动曝光"}
            "payload_index": payload_index
        },
        "tid": tid,
        "timestamp": timestamp,
        "method": "camera_exposure_mode_set"
    }
    client.publish(`thing/product/${gatewaySN}/services`, JSON.stringify(commandData), { qos: 0 }, (err) => {
        if (err) {
            console.log("消息发布失败", err);
        } else {
            console.log("负载控制—相机曝光模式设置", commandData);
            ElMessage.success('相机曝光模式设置');
        }
    });
}

// ——————————————————————————DRC info ——————————————————————————
// 获得DRC心跳
export function getDRCHeartbeat(){
    const commandData = {
        "data": {
            "timestamp": timestamp
        },
        "method": "heart_beat",
        // "seq": 1 // 文档显示废弃
    }
    client.subscribe(`thing/product/${gatewaySN}/drc/down`, JSON.stringify(commandData), { qos: 0 }, (res) => {

            console.log("result",res);
    });
}

// DRC-避障信息上报
export function reportObstacleInfo(){
    const commandData = {
        "method": "hsi_info_push"
    }
    client.subscribe(`thing/product/${gatewaySN}/drc/up`, JSON.stringify(commandData), { qos: 0 }, (err) => {
        if (err) {
            console.log("消息获取失败", err);
        } else {
            console.log("DRC-避障信息上报", commandData);
        }
    });
}

// DRC-图传链路延时信息上报
export function reportVideoLinkDelay(){
    const commandData = {
        "method": "delay_info_push"
    }
    client.subscribe(`thing/product/${gatewaySN}/drc/up`, JSON.stringify(commandData), { qos: 0 }, (err) => {
        if (err) {
            console.log("消息获取失败", err);
        } else {
            console.log("DRC-图传链路延时信息上报", commandData);
        }
    });
}

// DRC - DRC 链路状态通知
export function reportDRCStatus(){
    const commandData = {
        "method": "drc_status_notify"
    }
    client.subscribe(`thing/product/${gatewaySN}/events`, JSON.stringify(commandData), { qos: 0 }, (err) => {
        if (err) {
            console.log("消息获取失败", err);
        } else {
            onmessage = (message) => {
                console.log("DRC - DRC 链路状态通知", message);
            }
            console.log("DRC - DRC 链路状态通知", commandData);
        }
    });
}