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

// 请求授权结果通知
export function getNotifyOfControlAuth(){
    const commandData = {
        "method": "cloud_control_auth_notify"
        };
    client.subscribe(`thing/product/${gatewaySN}/events`, JSON.stringify(commandData), { qos: 0 }, (err) => {
        if (err) {
            console.log("消息获取失败", err);
        } else {
            console.log("请求授权结果通知", commandData);
        }
    });
}