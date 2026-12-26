import mitt, { Emitter } from 'mitt'

type Events = {
  deviceUpgrade: any; // 设备升级
  deviceLogUploadProgress: any // 设备日志上传
  flightTaskWs: any // 机场任务消息
  droneControlWs: any // 飞行指令信息
  droneControlMqttInfo: any // drc 链路通知
  flightAreasDroneLocationWs: any // 飞行区域飞机位置
  flightAreasSyncProgressWs: any // 飞行区域同步进度
  flightAreasUpdateWs: any // 飞行区域更新
};

const emitter: Emitter<Events> = mitt<Events>()

export default emitter
