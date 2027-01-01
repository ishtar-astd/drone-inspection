<script setup>
import { DRONE_TYPE } from '@/types/device';
import useAreaStore from "@/store/editOrOnduty/area"
import { ref, watch } from 'vue'
import { ElMessage } from 'element-plus';
const areaStore = useAreaStore()  
let relativeHeight = ref()
watch(relativeHeight, (newVal) => {
  areaStore.relativeHeight = newVal
})
// 过度速度滑块
const globalTransitionalSpeed = ref(0)
watch(globalTransitionalSpeed, (newVal) => {
  areaStore.globalTransitionalSpeed = newVal
})
// 返航高度
const globalRTHHeight = ref(0)
watch(globalRTHHeight, (newVal) => {
  areaStore.altitude = newVal
})
// 安全起飞高度
const takeOffSecurityHeight = ref(0)
watch(takeOffSecurityHeight, (newVal) => {
  areaStore.takeOffSecurityHeight = newVal
}) 

// 无人机机型数据
const droneType = ref('')
const droneTypeOptions = [
  {
    value: DRONE_TYPE.Mavic3EnterpriseAdvanced,
    label: 'M3E/T'
  },
  {
    value: DRONE_TYPE.M350,
    label: 'M350 RTK'
  },
  {
    value: DRONE_TYPE.M3D,
    label: 'M3D/M3DT'
  }
]
watch(droneType, (newVal) => {
  areaStore.droneType = newVal
})


// 航高模式
let heightMode = ref('')
let heightModeOptions = [
  {
    value: 'absolute',
    label: '绝对高度'
  },
  {
    value: 'relative',
    label: '相对高度'
  }
]
watch(heightMode, (newVal) => {
  areaStore.heightMode = newVal
})
// 无人机偏航角数据
const yawValue = ref('')
const yawOptions = [
  {
    value: 'followWayline',
    label: '沿航线方向'
  },
  {
    value: 'fixed',
    label: '锁定当前偏航角'
  },{
    value: 'towardPOI',
    label: '朝向兴趣点'
  },
]
watch(yawValue, (newVal) => {
  areaStore.yawValue = newVal
})
// 航点间云台俯仰角控制模式
let cameraPitchMode = ref('')
let cameraPitchModeOptions = [
  {
    value: 'usePointSetting',
    label: '依照每个航点设置'
  },
  {
    value: 'manual',
    label: '手动控制'
  }
]
watch(cameraPitchMode, (newVal) => {
  areaStore.cameraPitchMode = newVal
})

const dronePayLoad = ref('')
const dronePayLoadOptions = [
  {
    value: 0,
    label: '主云台'
  },
  {
    value: 1,
    label: '左舷侧'
  },
  {
    value: 2,
    label: '右舷侧'
  }
]

// 全局航线高度（相对起飞点高度）
let globalRouteHeight = ref(0)

// 无人机完成动作数据
let finishAction = ref('')
let finishActionOptions = [
  {
    value: 'goHome',
    label: '退出航线模式并返航'
  },
  {
    value: 'noAction',
    label: '飞行器完成航线任务后，退出航线模式'
  },
  {
    value: 'autoLand',
    label: '退出航线模式并原地降落。'
  },
  {
    value: 'gotoFirstWaypoint',
    label: '立即飞向起始点，到达后退出航线模式。'
  }
]
watch(finishAction, (newVal) => {
  areaStore.finishAction = newVal
})
// 航点飞行模式
let flyToWaylineMode = ref('')
let flyToWaylineModeOptions = [
  {
    value: 'safely',
    label: '安全模式'
  },
  {
    value: 'pointToPoint',
    label: '倾斜起飞模式'
  },
]

// 飞行器偏航角转动方向
const waypointHeadingPathMode = ref('')
const waypointHeadingPathModeOptions = [
  {
    value: 'clockwise',
    label: '顺时针'
  },
  {
    value: 'counterclockwise',
    label: '逆时针'
  },
  {
    value: 'followBadArc',
    label: '沿最短路径'
  }
]
// 全局航点转弯模式
const globalWaypointTurnMode = ref('')
const globalWaypointTurnModeOptions = [
  {
    value: 'coordinateTurn',
    label: '协调转弯，不过点，提前转弯'
  },
  {
    value: 'toPointAndStopWithDiscontinuityCurvature',
    label: '直线飞行，飞行器到点停'
  },
  {
    value: 'toPointAndStopWithContinuityCurvature',
    label: '曲线飞行，飞行器到点停'   
  },
  {
    value: 'toPointAndPassWithContinuityCurvature',
    label: '曲线飞行，飞行器过点不停'
  }
]
// 全局航段轨迹是否尽量贴合直线
const globalUseStraightLine = ref('')
const globalUseStraightLineOptions = [
  {
    value: 0,
    label: '航段轨迹全程为曲线'
  },
  {
    value: 1,
    label: '航段轨迹尽量贴合两点连线'
  }
]
// 是否使用全局航高
const isUseGlobalHeight = ref('')
const isUseGlobalSpeed = ref('')
const isUseGlobalWaypointTurnMode = ref('')
const isUseGlobalHeadingParam = ref('')
// 失控是否继续执行航线
const exitOnRCLost = ref('')
const exitOnRCLostOptions = [
  {
    value: 'goContinue',
    label: '继续执行航线'
  },
  {
    value: 'executeLostAction',
    label: '退出航线，执行失控动作'
  }
]
// 失控动作
const lostAction = ref('')
const lostActionOptions = [
  {
    value: 'goBack',
    label: '返航。飞行器从失控位置飞向起飞点'
  },
  {
    value: 'landing',
    label: '降落。飞行器从失控位置原地降落'
  },
  {
    value: 'hover',
    label: '悬停。飞行器从失控位置悬停'
  }
]
// 是否开启标定飞行
const isUseCaliFlightEnable = ref('')
// 云台俯仰角度(倾斜)
const inclinedGimbalPitch = ref(0)
// 飞行航线速度(倾斜)
const inclinedFlightSpeed = ref(0)
// 失控动作
const shootType = ref('')
const shootTypeOptions = [
  {
    value: 'time',
    label: '等时间拍照'
  },
  {
    value: 'distance',
    label: '等间隔拍照'
  }
]
// 航线方向
const direction = ref(0)
// 测区外扩距离
const margin = ref(0)
// 重叠率参数
const orthoLidarOverlapH = ref(0)
const orthoLidarOverlapW = ref(0)
const orthoCameraOverlapH = ref(0)
const orthoCameraOverlapW = ref(0)
const inclinedLidarOverlapH = ref(0)
const inclinedLidarOverlapW = ref(0)
const inclinedCameraOverlapH = ref(0)
const inclinedCameraOverlapW = ref(0)
const payloadPositionOptions = [
    { value: 0, label: '位置 0' },
    { value: 1, label: '位置 1' },
    { value: 2, label: '位置 2' }
    // 根据实际相机枚举值补充完整
];
const focusMode = ref('firstPoint'); // 负载对焦模式
const meteringMode = ref('average'); // 负载测光模式
const dewarpingEnable = ref(0); // 是否开启畸变矫正
const returnMode = ref('singleReturnStrongest'); // 激光雷达回波模式
const samplingRate = ref(60000); // 负载采样率
const scanningMode = ref('repetitive'); // 负载扫描模式
const modelColoringEnable = ref(0); // 真彩上色
const imageFormat = ref(['wide']); // 图片格式列表
// 航点动作
const actionActuatorFunc = ref('takePhoto')
watch(dronePayLoad, (newVal) => {
    areaStore.dronePayLoad = newVal;
});
watch(globalRouteHeight, (newVal) => {
    areaStore.globalRouteHeight = newVal;
});
watch(finishAction, (newVal) => {
    areaStore.finishAction = newVal;
});
watch(flyToWaylineMode, (newVal) => {
    areaStore.flyToWaylineMode = newVal;
});
watch(waypointHeadingPathMode, (newVal) => {
    areaStore.waypointHeadingPathMode = newVal;
});
watch(globalWaypointTurnMode, (newVal) => {
    areaStore.globalWaypointTurnMode = newVal;
});
watch(globalUseStraightLine, (newVal) => {
    areaStore.globalUseStraightLine = newVal;
});
watch(isUseGlobalHeight, (newVal) => {
    areaStore.isUseGlobalHeight = newVal;
});
watch(isUseGlobalSpeed, (newVal) => {
    areaStore.isUseGlobalSpeed = newVal;
});
watch(isUseGlobalWaypointTurnMode, (newVal) => {
    areaStore.isUseGlobalWaypointTurnMode = newVal;
});
watch(isUseGlobalHeadingParam, (newVal) => {
    areaStore.isUseGlobalHeadingParam = newVal;
});
watch(exitOnRCLost, (newVal) => {
    areaStore.exitOnRCLost = newVal;
});
watch(lostAction, (newVal) => {
    areaStore.lostAction = newVal;
});
watch(isUseCaliFlightEnable, (newVal) => {
    areaStore.isUseCaliFlightEnable = newVal;
});
watch(inclinedGimbalPitch, (newVal) => {
    areaStore.inclinedGimbalPitch = newVal;
});
watch(inclinedFlightSpeed, (newVal) => {
    areaStore.inclinedFlightSpeed = newVal;
});
watch(shootType, (newVal) => {
    areaStore.shootType = newVal;
});
watch(direction, (newVal) => {
    areaStore.direction = newVal;
});
watch(margin, (newVal) => {
    areaStore.margin = newVal;
});
watch(orthoLidarOverlapH, (newVal) => {
    areaStore.orthoLidarOverlapH = newVal;
});
watch(orthoLidarOverlapW, (newVal) => {
    areaStore.orthoLidarOverlapW = newVal;
});
watch(orthoCameraOverlapH, (newVal) => {
    areaStore.orthoCameraOverlapH = newVal;
});
watch(orthoCameraOverlapW, (newVal) => {
    areaStore.orthoCameraOverlapW = newVal;
});
watch(inclinedLidarOverlapH, (newVal) => {
    areaStore.inclinedLidarOverlapH = newVal;
});
watch(inclinedLidarOverlapW, (newVal) => {
    areaStore.inclinedLidarOverlapW = newVal;
});
watch(inclinedCameraOverlapH, (newVal) => {
    areaStore.inclinedCameraOverlapH = newVal;
});
watch(inclinedCameraOverlapW, (newVal) => {
    areaStore.inclinedCameraOverlapW = newVal;
});
watch(focusMode, (newVal) => {
    areaStore.focusMode = newVal;
});
watch(meteringMode, (newVal) => {
    areaStore.meteringMode = newVal;
});
watch(dewarpingEnable, (newVal) => {
    areaStore.dewarpingEnable = newVal;
});
watch(returnMode, (newVal) => {
    areaStore.returnMode = newVal;
});
watch(samplingRate, (newVal) => {
    areaStore.samplingRate = newVal;
});
watch(scanningMode, (newVal) => {
    areaStore.scanningMode = newVal;
});
watch(actionActuatorFunc, (newVal) => {
  areaStore.actionActuatorFunc = newVal
  console.log('actionActuatorFunc',newVal)
})
const actionActuatorFuncOptions = [
  {
    value: 'takePhoto',
    label: '单拍'
  },
  {
    value: 'startRecord',
    label: '开始录像'
  },
  {
    value: 'stopRecord',
    label: '结束录像'
  },
  {
    value: 'focus',
    label: '对焦'
  },
  {
    value: 'zoom',
    label: '变焦'
  }, {
    value: 'customDirName',
    label: '创建新文件夹'
  },
  {
    value: 'gimbalRotate',
    label: '旋转云台'
  },
  {
    value: 'rotateYaw',
    label: '飞行器偏航'
  },
  {
    value: 'hover',
    label: '悬停等待'
  },
  {
    value: 'gimbalEvenlyRotate',
    label: '航段间均匀转动云台pitch角'
  },
  {
    value: 'orientedShoot',
    label: '定向拍照动作'
  },
  {
    value: 'panoShot',
    label: '全景拍照动作'
  },
  {
    value: 'recordPointCloud',
    label: '点云录制操作'
  }
]
watch(actionActuatorFunc, (newVal) => {
    areaStore.actionActuatorFunc = newVal
    console.log('actionActuatorFunc',newVal)
})
// takePhoto 动作
const payloadPositionIndex = ref('')
const payloadPositionIndexOptions = [
  {
    value: 0,
    label: '主云台'
  },
  {
    value: 1,
    label: '左舷侧'
  },
  {
    value: 2,
    label: '右舷侧'
  }
]
watch(payloadPositionIndex, (newVal) => {
    areaStore.payloadPositionIndex = newVal
})
const actionTriggerParam = ref(0)
watch(actionTriggerParam, (newVal) => {
    areaStore.actionTriggerParam = newVal
})
const fileSuffixInput = ref('')// 输入框      
watch(fileSuffixInput,(newVal)=>{
    areaStore.fileSuffixInput = newVal
})                                                                                                                                                                                                                                                                                                                                                                                                         
const photoDroneList = ref(['ir'])
watch(photoDroneList,(newVal)=>{
    areaStore.photoDroneList = newVal
})
const isUseGlobalStorageType = ref(0)
watch(isUseGlobalStorageType,(newVal)=>{
    areaStore.isUseGlobalStorageType = newVal
})
// startRecord 动作
const startRecord_payloadPositionIndex = ref('')
const startRecord_payloadPositionIndexOptions = [
  {
    value: 0,
    label: '主云台'
  },
  {
    value: 1,
    label: '左舷侧'
  },
  {
    value: 2,
    label: '右舷侧'
  }
]
watch(startRecord_payloadPositionIndex, (newVal) => {
    areaStore.startRecord_payloadPositionIndex = newVal
})
const startRecord_fileSuffixInput = ref('')// 输入框
watch(startRecord_fileSuffixInput,(newVal)=>{
    areaStore.startRecord_fileSuffixInput = newVal
})
const startRecord_photoDroneList = ref(['ir'])
watch(startRecord_photoDroneList,(newVal)=>{
    areaStore.startRecord_photoDroneList = newVal
})
const startRecord_isUseGlobalStorageType = ref(0)
watch(startRecord_isUseGlobalStorageType,(newVal)=>{
    areaStore.startRecord_isUseGlobalStorageType = newVal
})
const stopRecord_payloadPositionIndex = ref('')
const stopRecord_payloadPositionIndexOptions = [
  {
    value: 0,
    label: '主云台'
  },
  {
    value: 1,
    label: '左舷侧'
  },
  {
    value: 2,
    label: '右舷侧'
  }
]
watch(stopRecord_payloadPositionIndex, (newVal) => {
    areaStore.stopRecord_payloadPositionIndex = newVal
})
const stopRecord_photoDroneList = ref(['ir'])
watch(stopRecord_photoDroneList,(newVal)=>{
    areaStore.stopRecord_photoDroneList = newVal
})

// focus 动作
const focus_payloadPositionIndex = ref('')
const focus_payloadPositionIndexOptions = [
    {
        value: 0,
        label: '主云台'
    },
    {
        value: 1,
        label: '左舷侧'
    },
    {
        value: 2,
        label: '右舷侧'
    }
]
watch(focus_payloadPositionIndex, (newVal) => {
    areaStore.focus_payloadPositionIndex = newVal
})
const focus_isPointFocus = ref(0)
watch(focus_isPointFocus, (newVal) => {
    areaStore.focus_isPointFocus = newVal
})
const focus_focusX = ref('')
watch(focus_focusX, (newVal) => {
    areaStore.focus_focusX = newVal
})
const focus_focusY = ref('')
watch(focus_focusY, (newVal) => {
    areaStore.focus_focusY = newVal
})
const focus_focusRegionWidth = ref('')
watch(focus_focusRegionWidth, (newVal) => {
    areaStore.focus_focusRegionWidth = newVal
})
const focus_focusRegionHeight = ref('')
watch(focus_focusRegionHeight, (newVal) => {
    areaStore.focus_focusRegionHeight = newVal
})
const focus_isInfiniteFocus = ref(0)
watch(focus_isInfiniteFocus, (newVal) => {
    areaStore.focus_isInfiniteFocus = newVal
})

// zoom 动作
const zoom_payloadPositionIndex = ref('')
const zoom_payloadPositionIndexOptions = [
    {
        value: 0,
        label: '主云台'
    },
    {
        value: 1,
        label: '左舷侧'
    },
    {
        value: 2,
        label: '右舷侧'
    }
]
watch(zoom_payloadPositionIndex, (newVal) => {
    areaStore.zoom_payloadPositionIndex = newVal
})
const zoom_focalLength = ref('')
watch(zoom_focalLength, (newVal) => {
    areaStore.zoom_focalLength = newVal
})

// customDirName 动作
const customDirName_payloadPositionIndex = ref('')
const customDirName_payloadPositionIndexOptions = [
    {
        value: 0,
        label: '主云台'
    },
    {
        value: 1,
        label: '左舷侧'
    },
    {
        value: 2,
        label: '右舷侧'
    }
]
watch(customDirName_payloadPositionIndex, (newVal) => {
    areaStore.customDirName_payloadPositionIndex = newVal
})
const customDirName_directoryName = ref('')
watch(customDirName_directoryName, (newVal) => {
    areaStore.customDirName_directoryName = newVal
})

// gimbalRotate 动作
const gimbalRotate_payloadPositionIndex = ref('')
const gimbalRotate_payloadPositionIndexOptions = [
    {
        value: 0,
        label: '主云台'
    },
    {
        value: 1,
        label: '左舷侧'
    },
    {
        value: 2,
        label: '右舷侧'
    }
]
watch(gimbalRotate_payloadPositionIndex, (newVal) => {
    areaStore.gimbalRotate_payloadPositionIndex = newVal
})
const gimbalRotate_gimbalHeadingYawBase = ref('north')
watch(gimbalRotate_gimbalHeadingYawBase, (newVal) => {
    areaStore.gimbalRotate_gimbalHeadingYawBase = newVal
})
const gimbalRotate_gimbalRotateMode = ref('absoluteAngle')
watch(gimbalRotate_gimbalRotateMode, (newVal) => {
    areaStore.gimbalRotate_gimbalRotateMode = newVal
})
const gimbalRotate_gimbalPitchRotateEnable = ref(false)
watch(gimbalRotate_gimbalPitchRotateEnable, (newVal) => {
    areaStore.gimbalRotate_gimbalPitchRotateEnable = newVal
})
const gimbalRotate_gimbalPitchRotateAngle = ref('')
watch(gimbalRotate_gimbalPitchRotateAngle, (newVal) => {
    areaStore.gimbalRotate_gimbalPitchRotateAngle = newVal
})
const gimbalRotate_gimbalRollRotateEnable = ref(false)
watch(gimbalRotate_gimbalRollRotateEnable, (newVal) => {
    areaStore.gimbalRotate_gimbalRollRotateEnable = newVal
})
const gimbalRotate_gimbalRollRotateAngle = ref('')
watch(gimbalRotate_gimbalRollRotateAngle, (newVal) => {
    areaStore.gimbalRotate_gimbalRollRotateAngle = newVal
})
const gimbalRotate_gimbalYawRotateEnable = ref(false)
watch(gimbalRotate_gimbalYawRotateEnable, (newVal) => {
    areaStore.gimbalRotate_gimbalYawRotateEnable = newVal
})
const gimbalRotate_gimbalYawRotateAngle = ref('')
watch(gimbalRotate_gimbalYawRotateAngle, (newVal) => {
    areaStore.gimbalRotate_gimbalYawRotateAngle = newVal
})
const gimbalRotate_gimbalRotateTimeEnable = ref(false)
watch(gimbalRotate_gimbalRotateTimeEnable, (newVal) => {
    areaStore.gimbalRotate_gimbalRotateTimeEnable = newVal
})
const gimbalRotate_gimbalRotateTime = ref('')
watch(gimbalRotate_gimbalRotateTime, (newVal) => {
    areaStore.gimbalRotate_gimbalRotateTime = newVal
})

// rotateYaw 动作
const rotateYaw_aircraftHeading = ref('')
watch(rotateYaw_aircraftHeading, (newVal) => {
    areaStore.rotateYaw_aircraftHeading = newVal
})
const rotateYaw_aircraftPathMode = ref('')
watch(rotateYaw_aircraftPathMode, (newVal) => {
    areaStore.rotateYaw_aircraftPathMode = newVal
})

// hover 动作
const hover_hoverTime = ref('')
watch(hover_hoverTime, (newVal) => {
    areaStore.hover_hoverTime = newVal
})

// accurateShoot 动作
const accurateShoot_gimbalPitchRotateAngle = ref('')
watch(accurateShoot_gimbalPitchRotateAngle, (newVal) => {
    areaStore.accurateShoot_gimbalPitchRotateAngle = newVal
})
const accurateShoot_gimbalYawRotateAngle = ref('')
watch(accurateShoot_gimbalYawRotateAngle, (newVal) => {
    areaStore.accurateShoot_gimbalYawRotateAngle = newVal
})
const accurateShoot_focusX = ref('')
watch(accurateShoot_focusX, (newVal) => {
    areaStore.accurateShoot_focusX = newVal
})
const accurateShoot_focusY = ref('')
watch(accurateShoot_focusY, (newVal) => {
    areaStore.accurateShoot_focusY = newVal
})
const accurateShoot_focusRegionWidth = ref('')
watch(accurateShoot_focusRegionWidth, (newVal) => {
    areaStore.accurateShoot_focusRegionWidth = newVal
})
const accurateShoot_focusRegionHeight = ref('')
const accurateShoot_focalLength = ref('')
const accurateShoot_aircraftHeading = ref('')
const accurateShoot_accurateFrameValid = ref(0)
const accurateShoot_payloadPositionIndex = ref('')
const accurateShoot_payloadPositionIndexOptions = [
    {
        value: 0,
        label: '主云台'
    },
    {
        value: 1,
        label: '左舷侧'
    },
    {
        value: 2,
        label: '右舷侧'
    }
]
const accurateShoot_payloadLensIndex = ref(['zoom'])
const accurateShoot_useGlobalPayloadLensIndex = ref(0)
const accurateShoot_targetAngle = ref('')
const accurateShoot_imageWidth = ref('')
const accurateShoot_imageHeight = ref('')
const accurateShoot_AFPos = ref('')
const accurateShoot_gimbalPort = ref('')
const accurateShoot_accurateCameraType = ref('')
const accurateShoot_accurateFilePath = ref('')
const accurateShoot_accurateFileMD5 = ref('')
const accurateShoot_accurateFileSize = ref('')
const accurateShoot_accurateFileSuffix = ref('')
const accurateShoot_accurateCameraApertue = ref('')
const accurateShoot_accurateCameraLuminance = ref('')
const accurateShoot_accurateCameraShutterTime = ref('')
const accurateShoot_accurateCameraISO = ref('')

// orientedShoot 动作
const orientedShoot_gimbalPitchRotateAngle = ref('')
const orientedShoot_gimbalYawRotateAngle = ref('')
const orientedShoot_focusX = ref('')
const orientedShoot_focusY = ref('')
const orientedShoot_focusRegionWidth = ref('')
const orientedShoot_focusRegionHeight = ref('')
const orientedShoot_focalLength = ref('')
const orientedShoot_aircraftHeading = ref('')
const orientedShoot_accurateFrameValid = ref(0)
const orientedShoot_payloadPositionIndex = ref('')
const orientedShoot_payloadPositionIndexOptions = [
    {
        value: 0,
        label: '主云台'
    },
    {
        value: 1,
        label: '左舷侧'
    },
    {
        value: 2,
        label: '右舷侧'
    }
]
const orientedShoot_payloadLensIndex = ref(['zoom'])
const orientedShoot_useGlobalPayloadLensIndex = ref(0)
const orientedShoot_targetAngle = ref('')
const orientedShoot_actionUUID = ref('')
const orientedShoot_imageWidth = ref('')
const orientedShoot_imageHeight = ref('')
const orientedShoot_AFPos = ref('')
const orientedShoot_gimbalPort = ref('')
const orientedShoot_orientedCameraType = ref('')
const orientedShoot_orientedFilePath = ref('')
const orientedShoot_orientedFileMD5 = ref('')
const orientedShoot_orientedFileSize = ref('')
const orientedShoot_orientedFileSuffix = ref('')
const orientedShoot_orientedCameraApertue = ref('')
const orientedShoot_orientedCameraLuminance = ref('')
const orientedShoot_orientedCameraShutterTime = ref('')
const orientedShoot_orientedCameraISO = ref('')
const orientedShoot_orientedPhotoMode = ref('')

// gimbalEvenlyRotate 动作
const gimbalEvenlyRotate_gimbalPitchRotateAngle = ref('')
const gimbalEvenlyRotate_payloadPositionIndex = ref('')
const gimbalEvenlyRotate_payloadPositionIndexOptions = [
    {
        value: 0,
        label: '主云台'
    },
    {
        value: 1,
        label: '左舷侧'
    },
    {
        value: 2,
        label: '右舷侧'
    }
]

// panoShot 动作
const panoShot_payloadPositionIndex = ref('')
const panoShot_payloadPositionIndexOptions = [
    {
        value: 0,
        label: '主云台'
    },
    {
        value: 1,
        label: '左舷侧'
    },
    {
        value: 2,
        label: '右舷侧'
    }
]
const panoShot_payloadLensIndex = ref(['zoom'])
const panoShot_useGlobalPayloadLensIndex = ref(0)
const panoShot_panoShotSubMode = ref('panoShot_360')

watch(accurateShoot_focusRegionHeight, (newVal) => {
    areaStore.accurateShoot_focusRegionHeight = newVal;
});
watch(accurateShoot_focalLength, (newVal) => {
    areaStore.accurateShoot_focalLength = newVal;
});
watch(accurateShoot_aircraftHeading, (newVal) => {
    areaStore.accurateShoot_aircraftHeading = newVal;
});
watch(accurateShoot_accurateFrameValid, (newVal) => {
    areaStore.accurateShoot_accurateFrameValid = newVal;
});
watch(accurateShoot_payloadPositionIndex, (newVal) => {
    areaStore.accurateShoot_payloadPositionIndex = newVal;
});
watch(accurateShoot_payloadLensIndex, (newVal) => {
    areaStore.accurateShoot_payloadLensIndex = newVal;
});
watch(accurateShoot_useGlobalPayloadLensIndex, (newVal) => {
    areaStore.accurateShoot_useGlobalPayloadLensIndex = newVal;
});
watch(accurateShoot_targetAngle, (newVal) => {
    areaStore.accurateShoot_targetAngle = newVal;
});
watch(accurateShoot_imageWidth, (newVal) => {
    areaStore.accurateShoot_imageWidth = newVal;
});
watch(accurateShoot_imageHeight, (newVal) => {
    areaStore.accurateShoot_imageHeight = newVal;
});
watch(accurateShoot_AFPos, (newVal) => {
    areaStore.accurateShoot_AFPos = newVal;
});
watch(accurateShoot_gimbalPort, (newVal) => {
    areaStore.accurateShoot_gimbalPort = newVal;
});
watch(accurateShoot_accurateCameraType, (newVal) => {
    areaStore.accurateShoot_accurateCameraType = newVal;
});
watch(accurateShoot_accurateFilePath, (newVal) => {
    areaStore.accurateShoot_accurateFilePath = newVal;
});
watch(accurateShoot_accurateFileMD5, (newVal) => {
    areaStore.accurateShoot_accurateFileMD5 = newVal;
});
watch(accurateShoot_accurateFileSize, (newVal) => {
    areaStore.accurateShoot_accurateFileSize = newVal;
});
watch(accurateShoot_accurateFileSuffix, (newVal) => {
    areaStore.accurateShoot_accurateFileSuffix = newVal;
});
watch(accurateShoot_accurateCameraApertue, (newVal) => {
    areaStore.accurateShoot_accurateCameraApertue = newVal;
});
watch(accurateShoot_accurateCameraLuminance, (newVal) => {
    areaStore.accurateShoot_accurateCameraLuminance = newVal;
});
watch(accurateShoot_accurateCameraShutterTime, (newVal) => {
    areaStore.accurateShoot_accurateCameraShutterTime = newVal;
});
watch(accurateShoot_accurateCameraISO, (newVal) => {
    areaStore.accurateShoot_accurateCameraISO = newVal;
});

watch(orientedShoot_gimbalPitchRotateAngle, (newVal) => {
    areaStore.orientedShoot_gimbalPitchRotateAngle = newVal;
});
watch(orientedShoot_gimbalYawRotateAngle, (newVal) => {
    areaStore.orientedShoot_gimbalYawRotateAngle = newVal;
});
watch(orientedShoot_focusX, (newVal) => {
    areaStore.orientedShoot_focusX = newVal;
});
watch(orientedShoot_focusY, (newVal) => {
    areaStore.orientedShoot_focusY = newVal;
});
watch(orientedShoot_focusRegionWidth, (newVal) => {
    areaStore.orientedShoot_focusRegionWidth = newVal;
});
watch(orientedShoot_focusRegionHeight, (newVal) => {
    areaStore.orientedShoot_focusRegionHeight = newVal;
});
watch(orientedShoot_focalLength, (newVal) => {
    areaStore.orientedShoot_focalLength = newVal;
});
watch(orientedShoot_aircraftHeading, (newVal) => {
    areaStore.orientedShoot_aircraftHeading = newVal;
});
watch(orientedShoot_accurateFrameValid, (newVal) => {
    areaStore.orientedShoot_accurateFrameValid = newVal;
});
watch(orientedShoot_payloadPositionIndex, (newVal) => {
    areaStore.orientedShoot_payloadPositionIndex = newVal;
});
watch(orientedShoot_payloadLensIndex, (newVal) => {
    areaStore.orientedShoot_payloadLensIndex = newVal;
});
watch(orientedShoot_useGlobalPayloadLensIndex, (newVal) => {
    areaStore.orientedShoot_useGlobalPayloadLensIndex = newVal;
});
watch(orientedShoot_targetAngle, (newVal) => {
    areaStore.orientedShoot_targetAngle = newVal;
});
watch(orientedShoot_actionUUID, (newVal) => {
    areaStore.orientedShoot_actionUUID = newVal;
});
watch(orientedShoot_imageWidth, (newVal) => {
    areaStore.orientedShoot_imageWidth = newVal;
});
watch(orientedShoot_imageHeight, (newVal) => {
    areaStore.orientedShoot_imageHeight = newVal;
});
watch(orientedShoot_AFPos, (newVal) => {
    areaStore.orientedShoot_AFPos = newVal;
});
watch(orientedShoot_gimbalPort, (newVal) => {
    areaStore.orientedShoot_gimbalPort = newVal;
});
watch(orientedShoot_orientedCameraType, (newVal) => {
    areaStore.orientedShoot_orientedCameraType = newVal;
});
watch(orientedShoot_orientedFilePath, (newVal) => {
    areaStore.orientedShoot_orientedFilePath = newVal;
});
watch(orientedShoot_orientedFileMD5, (newVal) => {
    areaStore.orientedShoot_orientedFileMD5 = newVal;
});
watch(orientedShoot_orientedFileSize, (newVal) => {
    areaStore.orientedShoot_orientedFileSize = newVal;
});
watch(orientedShoot_orientedFileSuffix, (newVal) => {
    areaStore.orientedShoot_orientedFileSuffix = newVal;
});
watch(orientedShoot_orientedCameraApertue, (newVal) => {
    areaStore.orientedShoot_orientedCameraApertue = newVal;
});
watch(orientedShoot_orientedCameraLuminance, (newVal) => {
    areaStore.orientedShoot_orientedCameraLuminance = newVal;
});
watch(orientedShoot_orientedCameraShutterTime, (newVal) => {
    areaStore.orientedShoot_orientedCameraShutterTime = newVal;
});
watch(orientedShoot_orientedCameraISO, (newVal) => {
    areaStore.orientedShoot_orientedCameraISO = newVal;
});
watch(orientedShoot_orientedPhotoMode, (newVal) => {
    areaStore.orientedShoot_orientedPhotoMode = newVal;
});

watch(gimbalEvenlyRotate_gimbalPitchRotateAngle, (newVal) => {
    areaStore.gimbalEvenlyRotate_gimbalPitchRotateAngle = newVal;
});
watch(gimbalEvenlyRotate_payloadPositionIndex, (newVal) => {
    areaStore.gimbalEvenlyRotate_payloadPositionIndex = newVal;
});

watch(panoShot_payloadPositionIndex, (newVal) => {
    areaStore.panoShot_payloadPositionIndex = newVal;
});
watch(panoShot_payloadLensIndex, (newVal) => {
    areaStore.panoShot_payloadLensIndex = newVal;
});
watch(panoShot_useGlobalPayloadLensIndex, (newVal) => {
    areaStore.panoShot_useGlobalPayloadLensIndex = newVal;
});
watch(panoShot_panoShotSubMode, (newVal) => {
    areaStore.panoShot_panoShotSubMode = newVal;
});
// 航点动作保存
const takePhotoEditFinish = () => {
  console.log('takePhotoEditFinish')
  ElMessage.success('航点动作保存成功')
}
const startRecordEditFinish = () => {
  console.log('startRecordEditFinish')
  ElMessage.success('航点动作保存成功')
}
const stopRecordEditFinish = () => {
  console.log('stopRecordEditFinish')
  ElMessage.success('航点动作保存成功')
}
const focusEditFinish = () => {
  console.log('focusEditFinish')
  ElMessage.success('航点动作保存成功')
}
const zoomEditFinish = () => {
  console.log('zoomEditFinish')
  ElMessage.success('航点动作保存成功')
}
const customDirNameEditFinish = () => {
  console.log('customDirNameEditFinish')
  ElMessage.success('航点动作保存成功')
}
const gimbalRotateEditFinish = () => {
  console.log('gimbalRotateEditFinish')
  ElMessage.success('航点动作保存成功')
}
const rotateYawEditFinish = () => {
  console.log('rotateYawEditFinish')
  ElMessage.success('航点动作保存成功')
}
const hoverEditFinish = () => {
  console.log('hoverEditFinish')
  ElMessage.success('航点动作保存成功')
}
const accurateShootEditFinish = () => {
  console.log('accurateShootEditFinish')
  ElMessage.success('航点动作保存成功')
}
const orientedShootEditFinish = () => {
  console.log('orientedShootEditFinish')
  ElMessage.success('航点动作保存成功')
}
const gimbalEvenlyRotateEditFinish = () => {
  console.log('gimbalEvenlyRotateEditFinish')
  ElMessage.success('航点动作保存成功')
}
const panoShotEditFinish = () => {
  console.log('panoShotEditFinish')
  ElMessage.success('航点动作保存成功')
}
const recordPointCloudEditFinish = () => {
  console.log('recordPointCloudEditFinish')
  ElMessage.success('航点动作保存成功')
}

</script>

<template>
        <div class="routeInfo">
          <!-- 机型选择 -->
          <div class="infoItem">
            <div class="infoName">
                机型
            </div>
            <el-select
                v-model="droneType"
                placeholder="DJI Cloud支持机型"
                size="small"
                style="width: 230px"
                >
                <el-option
                    v-for="item in droneTypeOptions"
                    :key="item.value"
                    :label="item.label"
                    :value="item.value"
                />
            </el-select>
          </div>
          <!-- 负载添加 -->
          <div class="infoItem">
            <div class="infoName">
                负载
            </div>
            <el-select
                v-model="dronePayLoad"
                placeholder="所选择机型的负载"
                size="small"
                style="width: 230px"
                >
                <el-option
                    v-for="item in dronePayLoadOptions"
                    :key="item.value"
                    :label="item.label"
                    :value="item.value"
                />
            </el-select>
          </div>
          <!-- 飞向首航点模式 -->
          <div class="infoItem">
            <div class="infoName">
                飞向首航点模式
            </div>
            <el-select
                v-model="flyToWaylineMode"
                placeholder="起飞方式选择"
                size="small"
                style="width: 230px"
                >
                <el-option
                    v-for="item in flyToWaylineModeOptions"
                    :key="item.value"
                    :label="item.label"
                    :value="item.value"
                />
            </el-select>
          </div>
          <!-- 无人机完成动作 -->
          <div class="infoItem">
            <div class="infoName">
                无人机完成动作
            </div>
            <el-select
                v-model="finishAction"
                placeholder="若飞行器退出了航线模式且进入失控状态，则会优先执行失控动作"
                size="small"
                style="width: 230px"
                >
                <el-option
                    v-for="item in finishActionOptions"
                    :key="item.value"
                    :label="item.label"
                    :value="item.value"
                />
            </el-select>
          </div>
          <!-- 失控是否继续执行航线 -->
          <div class="infoItem">
            <div class="infoName">
              失控是否继续执行航线
            </div>
            <el-select
                v-model="exitOnRCLost"
                placeholder="失控是否继续执行航线"
                size="small"
                style="width: 230px"
                >
                <el-option
                    v-for="item in exitOnRCLostOptions"
                    :key="item.value"
                    :label="item.label"
                    :value="item.value"
                />
            </el-select>
          </div>
          <!-- 高度模式 -->
          <div class="infoItem">
            <div class="infoName">
                高度模式
            </div>
            <el-select
                v-model="heightMode"
                placeholder="默认相对高度"
                size="small"
                style="width: 230px"
                >
                <el-option
                    v-for="item in heightModeOptions"
                    :key="item.value"
                    :label="item.label"
                    :value="item.value"
                />
            </el-select>
          </div>  
          <!-- 失控动作 -->
          <div class="infoItem">
            <div class="infoName">
              失控动作
            </div>
            <el-select
                v-model="lostAction"
                placeholder="失控动作选择"
                size="small"
                style="width: 230px"
                >
                <el-option
                    v-for="item in lostActionOptions"
                    :key="item.value"
                    :label="item.label"
                    :value="item.value"
                />
            </el-select>
          </div>
          <!-- 全局返航高度 -->
          <div class="infoItem">
            <div class="infoName">
              全局返航高度
            </div>
            <div class="slider-demo-block">
                <el-slider v-model="globalRTHHeight" show-input :min=20 :max=120 size="small" />
            </div>
          </div>
          <!-- 安全起飞高度 -->
          <div class="infoItem">
            <div class="infoName">
              安全起飞高度
            </div>
            <div class="slider-demo-block">
                <el-slider v-model="takeOffSecurityHeight" show-input :min=20 :max=120 size="small" />
            </div>
          </div>
          <!-- 全局航线高度 -->
          <div class="infoItem">
            <div class="infoName">
              全局航线高度
            </div>
            <div class="slider-demo-block">
                <el-slider v-model="globalRouteHeight" show-input :min=20 :max=120 size="small" />
            </div>
          </div>
          <!-- 全局航线过渡速度 -->
          <div class="infoItem">
            <div class="infoName">
              全局航线过渡速度
            </div>
            <div class="slider-demo-block">
                <el-slider v-model="globalTransitionalSpeed" show-input :min=1 :max=15 :step="1" size="small" />
            </div>
          </div>

          <!-- 飞行器偏航角模式 -->
          <div class="infoItem">
              <div class="infoName">
                  飞行器偏航角模式
              </div>
              <el-select
                  v-model="yawValue"
                  placeholder="建议沿航线方向"
                  size="small"
                  style="width: 230px"
                  >
                  <el-option
                      v-for="item in yawOptions"
                      :key="item.value"
                      :label="item.label"
                      :value="item.value"
                  />
              </el-select>
          </div>
          <!-- 飞行器偏航角转动方向 -->
          <div class="infoItem">
              <div class="infoName">
                飞行器偏航角转动方向
              </div>
              <el-select
                  v-model="waypointHeadingPathMode"
                  placeholder="飞行器偏航角转动方向设置"
                  size="small"
                  style="width: 230px"
                  >
                  <el-option
                      v-for="item in waypointHeadingPathModeOptions"
                      :key="item.value"
                      :label="item.label"
                      :value="item.value"
                  />
              </el-select>
          </div>
          <!-- 云台俯仰控制模式 -->
          <div class="infoItem">
              <div class="infoName">
                  云台俯仰控制模式
              </div>
              <el-select
                  v-model="cameraPitchMode"
                  placeholder="建议依照每个航点设置"
                  size="small"
                  style="width: 230px"
                  >
                  <el-option
                      v-for="item in cameraPitchModeOptions"
                      :key="item.value"
                      :label="item.label"
                      :value="item.value"
                  />
              </el-select>
          </div>
          <!-- 全局航点类型（全局航点转弯模式） -->
          <div class="infoItem">
              <div class="infoName">
                全局航点转弯模式
              </div>
              <el-select
                  v-model="globalWaypointTurnMode"
                  placeholder="全局航点转弯模式选择"
                  size="small"
                  style="width: 230px"
                  >
                  <el-option
                      v-for="item in globalWaypointTurnModeOptions"
                      :key="item.value"
                      :label="item.label"
                      :value="item.value"
                  />
              </el-select>
          </div>
          <!-- 全局航段轨迹是否尽量贴合直线 -->
          <div class="infoItem">
              <div class="infoName">
                全局航段轨迹是否尽量贴合直线
              </div>
              <el-select
                  v-model="globalUseStraightLine"
                  placeholder="全局航段轨迹是否尽量贴合直线"
                  size="small"
                  style="width: 230px"
                  >
                  <el-option
                      v-for="item in globalUseStraightLineOptions"
                      :key="item.value"
                      :label="item.label"
                      :value="item.value"
                  />
              </el-select>
          </div>
          <!-- 是否使用全局航高 -->
          <div class="infoItem">
              <div class="infoName">
                是否使用全局航高
              </div>
              <el-select
                  v-model="isUseGlobalHeight"
                  placeholder="是否使用全局航高"
                  size="small"
                  style="width: 230px"
                  >
                  <el-option
                      v-for="item in [{value: 0, label: '否'},{value: 1, label: '是'}]"
                      :key="item.value"
                      :label="item.label"
                      :value="item.value"
                  />
              </el-select>
          </div>
          <!-- 是否使用全局速度 -->
          <div class="infoItem">
              <div class="infoName">
                是否使用全局速度
              </div>
              <el-select
                  v-model="isUseGlobalSpeed"
                  placeholder="是否使用全局速度"
                  size="small"
                  style="width: 230px"
                  >
                  <el-option
                      v-for="item in [{value: 0, label: '否'},{value: 1, label: '是'}]"
                      :key="item.value"
                      :label="item.label"
                      :value="item.value"
                  />
              </el-select>
          </div>
          <!-- 是否使用全局偏航角模式参数 -->
          <div class="infoItem">
              <div class="infoName">
                是否使用全局偏航角模式参数
              </div>
              <el-select
                  v-model="isUseGlobalHeadingParam"
                  placeholder="是否使用全局偏航角模式参数"
                  size="small"
                  style="width: 230px"
                  >
                  <el-option
                      v-for="item in [{value: 0, label: '否'},{value: 1, label: '是'}]"
                      :key="item.value"
                      :label="item.label"
                      :value="item.value"
                  />
              </el-select>
          </div>
          <!-- 是否使用全局航点类型（全局航点转弯模式） -->
          <div class="infoItem">
              <div class="infoName">
                是否使用全局航点类型（全局航点转弯模式）
              </div>
              <el-select
                  v-model="isUseGlobalWaypointTurnMode"
                  placeholder="是否使用全局航点类型（全局航点转弯模式）"
                  size="small"
                  style="width: 230px"
                  >
                  <el-option
                      v-for="item in [{value: 0, label: '否'},{value: 1, label: '是'}]"
                      :key="item.value"
                      :label="item.label"
                      :value="item.value"
                  />
              </el-select>
          </div>
          <!-- 是否开启标定飞行 -->
          <!-- 仅适用于M300 RTK与M350 RTK机型 -->
          <div class="infoItem">
              <div class="infoName">
                是否开启标定飞行
              </div>
              <el-select
                  v-model="isUseCaliFlightEnable"
                  placeholder="是否使用标定飞行"
                  size="small"
                  style="width: 230px"
                  >
                  <el-option
                      v-for="item in [{value: 0, label: '否'},{value: 1, label: '是'}]"
                      :key="item.value"
                      :label="item.label"
                      :value="item.value"
                      :disabled="droneType !== DRONE_TYPE.M350 && droneType !== DRONE_TYPE.M300"
                  />
              </el-select>
          </div>
          <!-- 云台俯仰角度（倾斜）INT -->
          <div class="infoItem">
            <div class="infoName">
                云台俯仰角度（倾斜）
            </div>
            <div class="slider-demo-block">
                <el-slider v-model="inclinedGimbalPitch" show-input :min=-90 :max=30 :step="1" size="small" />
            </div>
          </div>
          <!-- 航线飞行速度（倾斜） -->
          <div class="infoItem">
            <div class="infoName">
                航线飞行速度（倾斜）
            </div>
            <div class="slider-demo-block">
                <el-slider v-model="inclinedFlightSpeed" show-input :min=1 :max=15 :step="1" size="small" />
            </div>
          </div>
          <!-- 拍照模式（定时或定距） -->
          <div class="infoItem">
              <div class="infoName">
                拍照模式
              </div>
              <el-select
                  v-model="shootType"
                  placeholder="请选择拍照模式"
                  size="small"
                  style="width: 230px"
                  >
                  <el-option
                      v-for="item in shootTypeOptions"
                      :key="item.value"
                      :label="item.label"
                      :value="item.value"
                      :disabled="droneType !== DRONE_TYPE.M350 && droneType !== DRONE_TYPE.M300"
                  />
              </el-select>
          </div>
          <!-- 航线方向 -->
          <div class="infoItem">
              <div class="infoName">
                  航线方向
              </div>
              <div class="slider-demo-block">
                  <el-slider v-model="direction" show-input :min="0" :max="360" :step="1" size="small" />
              </div>
          </div>
          <!-- 测区外扩距离 -->
          <div class="infoItem">
            <div class="infoName">
              测区外扩距离
            </div>
            <div class="slider-demo-block">
              <el-slider v-model="margin" show-input :min="0" :max="100" :step="1" size="small" />
            </div>
          </div>
        <!-- 重叠率参数 -->
        <div class="infoItem">
        <div class="infoName">
            重叠率参数
        </div>
        <div class="overlap-params">
            <!-- 激光航向重叠率（正射） -->
            <div class="overlap-item">
            <div class="overlap-name">
                激光航向重叠率（正射）
            </div>
            <el-slider v-model="orthoLidarOverlapH" show-input :min="0" :max="100" :step="1" size="small" />
            </div>
            <!-- 激光旁向重叠率（正射） -->
            <div class="overlap-item">
            <div class="overlap-name">
                激光旁向重叠率（正射）
            </div>
            <el-slider v-model="orthoLidarOverlapW" show-input :min="0" :max="100" :step="1" size="small" />
            </div>
            <!-- 可见光航向重叠率（正射） -->
            <div class="overlap-item">
            <div class="overlap-name">
                可见光航向重叠率（正射）
            </div>
            <el-slider v-model="orthoCameraOverlapH" show-input :min="0" :max="100" :step="1" size="small" />
            </div>
            <!-- 可见光旁向重叠率（正射） -->
            <div class="overlap-item">
            <div class="overlap-name">
                可见光旁向重叠率（正射）
            </div>
            <el-slider v-model="orthoCameraOverlapW" show-input :min="0" :max="100" :step="1" size="small" />
            </div>
            <!-- 激光航向重叠率（倾斜） -->
            <div class="overlap-item">
            <div class="overlap-name">
                激光航向重叠率（倾斜）
            </div>
            <el-slider v-model="inclinedLidarOverlapH" show-input :min="0" :max="100" :step="1" size="small" />
            </div>
            <!-- 激光旁向重叠率（倾斜） -->
            <div class="overlap-item">
            <div class="overlap-name">
                激光旁向重叠率（倾斜）
            </div>
            <el-slider v-model="inclinedLidarOverlapW" show-input :min="0" :max="100" :step="1" size="small" />
            </div>
            <!-- 可见光航向重叠率（倾斜） -->
            <div class="overlap-item">
            <div class="overlap-name">
                可见光航向重叠率（倾斜）
            </div>
            <el-slider v-model="inclinedCameraOverlapH" show-input :min="0" :max="100" :step="1" size="small" />
            </div>
            <!-- 可见光旁向重叠率（倾斜） -->
            <div class="overlap-item">
            <div class="overlap-name">
                可见光旁向重叠率（倾斜）
            </div>
            <el-slider v-model="inclinedCameraOverlapW" show-input :min="0" :max="100" :step="1" size="small" />
            </div>
        </div>
        </div>
        <div>
        <!-- 负载挂载位置 -->
        <div class="infoItem">
        <div class="infoName">负载挂载位置</div>
        <el-select
            v-model="payloadPositionIndex"
            placeholder="请选择负载挂载位置"
            size="small"
            style="width: 230px"
        >
            <el-option
            v-for="item in payloadPositionOptions"
            :key="item.value"
            :label="item.label"
            :value="item.value"
            />
        </el-select>
        </div>

        <!-- 负载对焦模式 -->
        <div class="infoItem">
        <div class="infoName">负载对焦模式</div>
        <el-select
            v-model="focusMode"
            placeholder="请选择对焦模式"
            size="small"
            style="width: 230px"
        >
            <el-option
            v-for="item in [{ value: 'firstPoint', label: '首个航点自动对焦' }, { value: 'custom', label: '标定对焦值对焦' }]"
            :key="item.value"
            :label="item.label"
            :value="item.value"
            />
        </el-select>
        </div>

        <!-- 负载测光模式 -->
        <div class="infoItem">
        <div class="infoName">负载测光模式</div>
        <el-select
            v-model="meteringMode"
            placeholder="请选择测光模式"
            size="small"
            style="width: 230px"
        >
            <el-option
            v-for="item in [{ value: 'average', label: '全局测光' }, { value: 'spot', label: '点测光' }]"
            :key="item.value"
            :label="item.label"
            :value="item.value"
            />
        </el-select>
        </div>

        <!-- 是否开启畸变矫正 -->
        <div class="infoItem">
        <div class="infoName">是否开启畸变矫正</div>
        <el-select
            v-model="dewarpingEnable"
            placeholder="是否开启畸变矫正"
            size="small"
            style="width: 230px"
        >
            <el-option
            v-for="item in [{ value: 0, label: '不开启' }, { value: 1, label: '开启' }]"
            :key="item.value"
            :label="item.label"
            :value="item.value"
            />
        </el-select>
        </div>

        <!-- 激光雷达回波模式 -->
        <div class="infoItem">
        <div class="infoName">激光雷达回波模式</div>
        <el-select
            v-model="returnMode"
            placeholder="请选择回波模式"
            size="small"
            style="width: 230px"
        >
            <el-option
            v-for="item in [
                { value: 'singleReturnStrongest', label: '单回波' },
                { value: 'dualReturn', label: '双回波' },
                { value: 'tripleReturn', label: '三回波' }
            ]"
            :key="item.value"
            :label="item.label"
            :value="item.value"
            />
        </el-select>
        </div>

        <!-- 负载采样率 -->
        <div class="infoItem">
        <div class="infoName">负载采样率</div>
        <el-select
            v-model="samplingRate"
            placeholder="请选择采样率"
            size="small"
            style="width: 230px"
        >
            <el-option
            v-for="rate in [60000, 80000, 120000, 160000, 180000, 240000]"
            :key="rate"
            :label="`${rate} Hz`"
            :value="rate"
            />
        </el-select>
        </div>

        <!-- 负载扫描模式 -->
        <div class="infoItem">
        <div class="infoName">负载扫描模式</div>
        <el-select
            v-model="scanningMode"
            placeholder="请选择扫描模式"
            size="small"
            style="width: 230px"
        >
            <el-option
            v-for="item in [{ value: 'repetitive', label: '重复扫描' }, { value: 'nonRepetitive', label: '非重复扫描' }]"
            :key="item.value"
            :label="item.label"
            :value="item.value"
            />
        </el-select>
        </div>

        <!-- 真彩上色 -->
        <div class="infoItem">
        <div class="infoName">真彩上色</div>
        <el-select
            v-model="modelColoringEnable"
            placeholder="是否开启真彩上色"
            size="small"
            style="width: 230px"
        >
            <el-option
            v-for="item in [{ value: 0, label: '不上色' }, { value: 1, label: '真彩上色' }]"
            :key="item.value"
            :label="item.label"
            :value="item.value"
            />
        </el-select>
        </div>

        <!-- 图片格式列表 -->
        <div class="infoItem">
        <div class="infoName">图片格式列表</div>
        <el-select
            v-model="imageFormat"
            multiple
            placeholder="请选择图片格式"
            size="small"
            style="width: 230px"
        >
            <el-option
            v-for="item in [
                { value: 'wide', label: '广角镜头照片' },
                { value: 'zoom', label: '变焦镜头照片' },
                { value: 'ir', label: '红外镜头照片' },
                { value: 'narrow_band', label: '窄带镜头照片' },
                { value: 'visible', label: '可见光照片' }
            ]"
            :key="item.value"
            :label="item.label"
            :value="item.value"
            />
        </el-select>
        </div>
    </div>
          <!-- 航点动作统一设置 -->
          <!-- 航点动作类型 -->
          <div class="infoItem">
              <div class="infoName">
                航点动作类型
              </div>
              <el-select
                  v-model="actionActuatorFunc"
                  placeholder="航点动作类型选择"
                  size="small"
                  style="width: 230px"
                  >
                  <el-option
                      v-for="item in actionActuatorFuncOptions"
                      :key="item.value"
                      :label="item.label"
                      :value="item.value"
                  />
              </el-select>
          </div>

          <!-- takePhoto -->
          <div v-if="actionActuatorFunc === 'takePhoto'" >
            <div class="infoName" style="font-size: 15px;color: var(--command-accent);">
                航点拍摄
            </div>
            <!-- 负载挂载位置 -->
            <div class="infoItem">
                <div class="infoName">
                  负载挂载位置
                </div>
                <el-select
                    v-model="payloadPositionIndex"
                    placeholder="负载挂载位置选择"
                    size="small"
                    style="width: 230px"
                    >
                    <el-option
                        v-for="item in payloadPositionIndexOptions"
                        :key="item.value"
                        :label="item.label"
                        :value="item.value"
                    />
                </el-select>
            </div>
            <!-- 拍摄照片文件后缀 -->
            <div class="infoItem">
                <div class="infoName">
                  拍摄照片文件后缀
                </div>
                <el-input v-model="fileSuffixInput" size="small" style="width: 230px;"/>
            </div>
            <!-- 镜头选择 -->
            <div class="infoItem">
              <div class="infoName">
                    镜头选择
              </div>
              <el-checkbox-group v-model="photoDroneList" :min="0" :max="4">
                    <el-checkbox label="红外镜头" value="ir" />
                    <el-checkbox label="广角镜头" value="wide" />
                    <el-checkbox label="变焦镜头" value="zoom" />
                    <el-checkbox label="可见光镜头" value="visable" />
                </el-checkbox-group>
            </div>
            <!-- 是否使用全局存储类型	 -->
            <div class="infoItem">
                <div class="infoName">
                  是否使用全局存储类型
                </div>
                <el-select
                    v-model="isUseGlobalStorageType"
                    placeholder="是否使用全局存储类型"
                    size="small"
                    style="width: 230px"
                    >
                    <el-option
                        v-for="item in [{value: 0, label: '否'},{value: 1, label: '是'}]"
                        :key="item.value"
                        :label="item.label"
                        :value="item.value"
                    />
                </el-select>
            </div>
            <el-button type="primary" size="small" style="margin-left:25%;" @click="takePhotoEditFinish()">航点动作设置完成</el-button>
          </div>

          <!-- startRecord -->
          <div v-else-if="actionActuatorFunc == 'startRecord'">
            <div class="infoName" style="font-size: 15px;color: var(--command-accent);">
                开始录像
            </div>
            <div class="infoItem">
              <div class="infoName">
                负载挂载位置
              </div>
              <el-select
                  v-model="startRecord_payloadPositionIndex"
                  placeholder="负载挂载位置选择"
                  size="small"
                  style="width: 230px"
                  >
                  <el-option
                      v-for="item in startRecord_payloadPositionIndexOptions"
                      :key="item.value"
                      :label="item.label"
                      :value="item.value"
                  />
              </el-select>
            </div>
            <!-- 拍摄照片文件后缀 -->
            <div class="infoItem">
                <div class="infoName">
                  拍摄照片文件后缀
                </div>
                <el-input v-model="startRecord_fileSuffixInput" size="small" style="width: 230px;"/>
            </div>
            <!-- 镜头选择 -->
            <div class="infoItem">
              <div class="infoName">
                    镜头选择
              </div>
              <el-checkbox-group v-model="startRecord_photoDroneList" :min="0" :max="4">
                    <el-checkbox label="红外镜头" value="ir" />
                    <el-checkbox label="广角镜头" value="wide" />
                    <el-checkbox label="变焦镜头" value="zoom" />
                    <el-checkbox label="可见光镜头" value="visable" />
                </el-checkbox-group>
            </div>
            <!-- 是否使用全局存储类型	 -->
            <div class="infoItem">
                <div class="infoName">
                  是否使用全局存储类型
                </div>
                <el-select
                    v-model="startRecord_isUseGlobalStorageType"
                    placeholder="是否使用全局存储类型"
                    size="small"
                    style="width: 230px"
                    >
                    <el-option
                        v-for="item in [{value: 0, label: '否'},{value: 1, label: '是'}]"
                        :key="item.value"
                        :label="item.label"
                        :value="item.value"
                    />
                </el-select>
            </div>
            <el-button type="primary" size="small" style="margin-left:25%;" @click="startRecordEditFinish()">航点动作设置完成</el-button>
          </div>

          <!-- stopRecord -->
          <div v-else-if="actionActuatorFunc == 'stopRecord'">
            <div class="infoName" style="font-size: 15px;color: var(--command-accent);">
                停止录像
            </div>
            <div class="infoItem">
              <div class="infoName">
                负载挂载位置
              </div>
              <el-select
                  v-model="stopRecord_payloadPositionIndex"
                  placeholder="负载挂载位置选择"
                  size="small"
                  style="width: 230px"
                  >
                  <el-option
                      v-for="item in stopRecord_payloadPositionIndexOptions"
                      :key="item.value"
                      :label="item.label"
                      :value="item.value"
                  />
              </el-select>
            </div>
            <!-- 镜头选择 -->
            <div class="infoItem">
              <div class="infoName">
                    镜头选择
              </div>
              <el-checkbox-group v-model="stopRecord_photoDroneList" :min="0" :max="4">
                    <el-checkbox label="红外镜头" value="ir" />
                    <el-checkbox label="广角镜头" value="wide" />
                    <el-checkbox label="变焦镜头" value="zoom" />
                    <el-checkbox label="可见光镜头" value="visable" />
                </el-checkbox-group>
            </div>
            <el-button type="primary" size="small" style="margin-left:25%;" @click="stopRecordEditFinish()">航点动作设置完成</el-button>
          </div>

          <!-- focus -->
          <div v-else-if="actionActuatorFunc == 'focus'">
            <div class="infoName" style="font-size: 15px;color: var(--command-accent);">
                对焦
            </div>
            <!-- 负载挂载位置 -->
            <div class="infoItem">
                <div class="infoName">
                    负载挂载位置
                </div>
                <el-select v-model="focus_payloadPositionIndex" placeholder="负载挂载位置选择" size="small" style="width: 230px">
                    <el-option v-for="item in focus_payloadPositionIndexOptions" :key="item.value" :label="item.label" :value="item.value" />
                </el-select>
            </div>
            <!-- 是否点对焦 -->
            <div class="infoItem">
                <div class="infoName">
                    是否点对焦
                </div>
                <el-radio-group v-model="focus_isPointFocus">
                    <el-radio :label="0">区域对焦</el-radio>
                    <el-radio :label="1">点对焦</el-radio>
                </el-radio-group>
            </div>
            <!-- 对焦点位置 -->
            <div class="infoItem">
                <div class="infoName">
                    对焦点位置
                </div>
                <div>
                    <el-input v-model="focus_focusX" placeholder="X轴坐标" size="small" style="width: 100px" />
                    <el-input v-model="focus_focusY" placeholder="Y轴坐标" size="small" style="width: 100px" />
                </div>
            </div>
            <!-- 对焦区域宽度比和高度比 -->
            <div class="infoItem" v-if="focus_isPointFocus === 0">
                <div class="infoName">
                    对焦区域大小
                </div>
                <div>
                    <el-input v-model="focus_focusRegionWidth" placeholder="宽度比" size="small" style="width: 100px" />
                    <el-input v-model="focus_focusRegionHeight" placeholder="高度比" size="small" style="width: 100px" />
                </div>
            </div>
            <!-- 是否无穷远对焦 -->
            <div class="infoItem">
                <div class="infoName">
                    是否无穷远对焦
                </div>
                <el-radio-group v-model="focus_isInfiniteFocus">
                    <el-radio :label="0">非无穷远对焦</el-radio>
                    <el-radio :label="1">无穷远对焦</el-radio>
                </el-radio-group>
            </div>
            <el-button type="primary" size="small" style="margin-left:25%;" @click="focusEditFinish()">航点动作设置完成</el-button>
          </div>

          <!-- zoom -->
          <div v-else-if="actionActuatorFunc == 'zoom'">
            <div class="infoName" style="font-size: 15px;color: var(--command-accent);">
                变焦
            </div>
            <!-- 负载挂载位置 -->
            <div class="infoItem">
                <div class="infoName">
                    负载挂载位置
                </div>
                <el-select v-model="zoom_payloadPositionIndex" placeholder="负载挂载位置选择" size="small" style="width: 230px">
                    <el-option v-for="item in zoom_payloadPositionIndexOptions" :key="item.value" :label="item.label" :value="item.value" />
                </el-select>
            </div>
            <!-- 变焦焦距 -->
            <div class="infoItem">
                <div class="infoName">
                    变焦焦距
                </div>
                <el-input v-model="zoom_focalLength" placeholder="请输入焦距" size="small" style="width: 230px" />
            </div>
            <el-button type="primary" size="small" style="margin-left:25%;" @click="zoomEditFinish()">航点动作设置完成</el-button>

          </div>

          <!-- customDirName -->
          <div v-else-if="actionActuatorFunc == 'customDirName'">
            <div class="infoName" style="font-size: 15px;color: var(--command-accent);">
                新建文件夹
            </div>
            <!-- 负载挂载位置 -->
            <div class="infoItem">
                <div class="infoName">
                    负载挂载位置
                </div>
                <el-select v-model="customDirName_payloadPositionIndex" placeholder="负载挂载位置选择" size="small" style="width: 230px">
                    <el-option v-for="item in customDirName_payloadPositionIndexOptions" :key="item.value" :label="item.label" :value="item.value" />
                </el-select>
            </div>
            <!-- 新文件夹的名称 -->
            <div class="infoItem">
                <div class="infoName">
                    新文件夹的名称
                </div>
                <el-input v-model="customDirName_directoryName" placeholder="请输入文件夹名称" size="small" style="width: 230px" />
            </div>
            <el-button type="primary" size="small" style="margin-left:25%;" @click="customDirNameEditFinish()">航点动作设置完成</el-button>

          </div>

          <!-- gimbalRotate -->
          <div v-else-if="actionActuatorFunc == 'gimbalRotate'">
            <div class="infoName" style="font-size: 15px;color: var(--command-accent);">
                云台转动
            </div>
              <!-- 负载挂载位置 -->
              <div class="infoItem">
                  <div class="infoName">
                      负载挂载位置
                  </div>
                  <el-select v-model="gimbalRotate_payloadPositionIndex" placeholder="负载挂载位置选择" size="small" style="width: 230px">
                      <el-option v-for="item in gimbalRotate_payloadPositionIndexOptions" :key="item.value" :label="item.label" :value="item.value" />
                  </el-select>
              </div>
              <!-- 云台偏航角转动坐标系 -->
              <div class="infoItem">
                  <div class="infoName">
                      云台偏航角转动坐标系
                  </div>
                  <el-select v-model="gimbalRotate_gimbalHeadingYawBase" placeholder="请选择坐标系" size="small" style="width: 230px">
                      <el-option value="north" label="相对地理北" />
                  </el-select>
              </div>
              <!-- 云台转动模式 -->
              <div class="infoItem">
                  <div class="infoName">
                      云台转动模式
                  </div>
                  <el-select v-model="gimbalRotate_gimbalRotateMode" placeholder="请选择转动模式" size="small" style="width: 230px">
                      <el-option value="absoluteAngle" label="绝对角度" />
                  </el-select>
              </div>
              <!-- 云台Pitch转动 -->
              <div class="infoItem">
                  <div class="infoName">
                      云台Pitch转动
                  </div>
                  <div>
                      <el-checkbox v-model="gimbalRotate_gimbalPitchRotateEnable" label="使能" />
                      <el-input v-model="gimbalRotate_gimbalPitchRotateAngle" placeholder="转动角度" size="small" style="width: 100px" />
                  </div>
              </div>
              <!-- 云台Roll转动 -->
              <div class="infoItem">
                  <div class="infoName">
                      云台Roll转动
                  </div>
                  <div>
                      <el-checkbox v-model="gimbalRotate_gimbalRollRotateEnable" label="使能" />
                      <el-input v-model="gimbalRotate_gimbalRollRotateAngle" placeholder="转动角度" size="small" style="width: 100px" />
                  </div>
              </div>
              <!-- 云台Yaw转动 -->
              <div class="infoItem">
                  <div class="infoName">
                      云台Yaw转动
                  </div>
                  <div>
                      <el-checkbox v-model="gimbalRotate_gimbalYawRotateEnable" label="使能" />
                      <el-input v-model="gimbalRotate_gimbalYawRotateAngle" placeholder="转动角度" size="small" style="width: 100px" />
                  </div>
              </div>
              <!-- 云台转动时间 -->
              <div class="infoItem">
                  <div class="infoName">
                      云台转动时间
                  </div>
                  <div>
                      <el-checkbox v-model="gimbalRotate_gimbalRotateTimeEnable" label="使能" />
                      <el-input v-model="gimbalRotate_gimbalRotateTime" placeholder="完成转动用时" size="small" style="width: 100px" />
                  </div>
              </div>
            <el-button type="primary" size="small" style="margin-left:25%;" @click="gimbalRotateEditFinish()">航点动作设置完成</el-button>

          </div>

          <!-- rotateYaw -->
          <div v-else-if="actionActuatorFunc == 'rotateYaw'">
              <div class="infoName" style="font-size: 15px;color: var(--command-accent);">
                  飞行器偏航角转动
              </div>
              <!-- 飞行器目标偏航角（相对于地理北） -->
              <div class="infoItem">
                  <div class="infoName">
                      飞行器目标偏航角
                  </div>
                  <el-input v-model="rotateYaw_aircraftHeading" placeholder="请输入偏航角" size="small" style="width: 230px" />
              </div>
              <!-- 飞行器偏航角转动模式 -->
              <div class="infoItem">
                  <div class="infoName">
                      飞行器偏航角转动模式
                  </div>
                  <el-select v-model="rotateYaw_aircraftPathMode" placeholder="请选择转动模式" size="small" style="width: 230px">
                      <el-option value="clockwise" label="顺时针旋转" />
                      <el-option value="counterClockwise" label="逆时针旋转" />
                  </el-select>
              </div>
            <el-button type="primary" size="small" style="margin-left:25%;" @click="rotateYawEditFinish()">航点动作设置完成</el-button>

          </div>

          <!-- hover -->
          <div v-else-if="actionActuatorFunc == 'hover'">
              <div class="infoName" style="font-size: 15px;color: var(--command-accent);">
                  飞行器悬停
              </div>
              <!-- 飞行器悬停等待时间 -->
              <div class="infoItem">
                  <div class="infoName">
                      飞行器悬停等待时间
                  </div>
                  <el-input v-model="hover_hoverTime" placeholder="请输入等待时间" size="small" style="width: 230px" />
              </div>
            <el-button type="primary" size="small" style="margin-left:25%;" @click="hoverEditFinish()">航点动作设置完成</el-button>

          </div>

          <!-- accurateShoot -->
          <div v-else-if="actionActuatorFunc == 'accurateShoot'">
              <div class="infoName" style="font-size: 15px;color: var(--command-accent);">
                  精准复拍
              </div>
              <!-- 云台Pitch转动角度 -->
              <div class="infoItem">
                  <div class="infoName">
                      云台Pitch转动角度
                  </div>
                  <el-input v-model="accurateShoot_gimbalPitchRotateAngle" placeholder="请输入角度" size="small" style="width: 230px" />
              </div>
              <!-- 云台Yaw转动角度 -->
              <div class="infoItem">
                  <div class="infoName">
                      云台Yaw转动角度
                  </div>
                  <el-input v-model="accurateShoot_gimbalYawRotateAngle" placeholder="请输入角度" size="small" style="width: 230px" />
              </div>
              <!-- 目标选中框中心坐标 -->
              <div class="infoItem">
                  <div class="infoName">
                      目标选中框中心坐标
                  </div>
                  <div>
                      <el-input v-model="accurateShoot_focusX" placeholder="水平坐标" size="small" style="width: 100px" />
                      <el-input v-model="accurateShoot_focusY" placeholder="竖直坐标" size="small" style="width: 100px" />
                  </div>
              </div>
              <!-- 目标选中框宽高 -->
              <div class="infoItem">
                  <div class="infoName">
                      目标选中框宽高
                  </div>
                  <div>
                      <el-input v-model="accurateShoot_focusRegionWidth" placeholder="宽度" size="small" style="width: 100px" />
                      <el-input v-model="accurateShoot_focusRegionHeight" placeholder="高度" size="small" style="width: 100px" />
                  </div>
              </div>
              <!-- 变焦焦距 -->
              <div class="infoItem">
                  <div class="infoName">
                      变焦焦距
                  </div>
                  <el-input v-model="accurateShoot_focalLength" placeholder="请输入焦距" size="small" style="width: 230px" />
              </div>
              <!-- 飞行器目标偏航角（相对于地理北） -->
              <div class="infoItem">
                  <div class="infoName">
                      飞行器目标偏航角
                  </div>
                  <el-input v-model="accurateShoot_aircraftHeading" placeholder="请输入偏航角" size="small" style="width: 230px" />
              </div>
              <!-- 是否框选精准复拍目标 -->
              <div class="infoItem">
                  <div class="infoName">
                      是否框选精准复拍目标
                  </div>
                  <el-radio-group v-model="accurateShoot_accurateFrameValid">
                      <el-radio :label="1">已框选目标物</el-radio>
                      <el-radio :label="0">未框选目标物</el-radio>
                  </el-radio-group>
              </div>
              <!-- 负载挂载位置 -->
              <div class="infoItem">
                  <div class="infoName">
                      负载挂载位置
                  </div>
                  <el-select v-model="accurateShoot_payloadPositionIndex" placeholder="负载挂载位置选择" size="small" style="width: 230px">
                      <el-option v-for="item in accurateShoot_payloadPositionIndexOptions" :key="item.value" :label="item.label" :value="item.value" />
                  </el-select>
              </div>
              <!-- 拍摄照片存储类型 -->
              <div class="infoItem">
                  <div class="infoName">
                      拍摄照片存储类型
                  </div>
                  <el-checkbox-group v-model="accurateShoot_payloadLensIndex">
                      <el-checkbox label="zoom" /> 变焦镜头
                      <el-checkbox label="wide" /> 广角镜头
                      <el-checkbox label="ir" /> 红外镜头
                  </el-checkbox-group>
              </div>
              <!-- 是否使用全局存储类型 -->
              <div class="infoItem">
                  <div class="infoName">
                      是否使用全局存储类型
                  </div>
                  <el-radio-group v-model="accurateShoot_useGlobalPayloadLensIndex">
                      <el-radio :label="0">不使用全局设置</el-radio>
                      <el-radio :label="1">使用全局设置</el-radio>
                  </el-radio-group>
              </div>
              <!-- 目标框角度 -->
              <div class="infoItem">
                  <div class="infoName">
                      目标框角度
                  </div>
                  <el-input v-model="accurateShoot_targetAngle" placeholder="请输入角度" size="small" style="width: 230px" />
              </div>
              <!-- 照片宽度和高度 -->
              <div class="infoItem">
                  <div class="infoName">
                      照片尺寸
                  </div>
                  <div>
                      <el-input v-model="accurateShoot_imageWidth" placeholder="宽度" size="small" style="width: 100px" />
                      <el-input v-model="accurateShoot_imageHeight" placeholder="高度" size="small" style="width: 100px" />
                  </div>
              </div>
              <!-- AF电机位置 -->
              <div class="infoItem">
                  <div class="infoName">
                      AF电机位置
                  </div>
                  <el-input v-model="accurateShoot_AFPos" placeholder="请输入位置" size="small" style="width: 230px" />
              </div>
              <!-- 云台端口号 -->
              <div class="infoItem">
                  <div class="infoName">
                      云台端口号
                  </div>
                  <el-input v-model="accurateShoot_gimbalPort" placeholder="请输入端口号" size="small" style="width: 230px" />
              </div>
              <!-- 相机类型 -->
              <div class="infoItem">
                  <div class="infoName">
                      相机类型
                  </div>
                  <el-select v-model="accurateShoot_accurateCameraType" placeholder="请选择相机类型" size="small" style="width: 230px">
                      <el-option value="52" label="M30双光相机" />
                      <el-option value="53" label="M30T三光相机" />
                      <el-option value="42" label="H20" />
                      <el-option value="43" label="H20T" />
                      <el-option value="82" label="H30" />
                      <el-option value="83" label="H30T" />
                  </el-select>
              </div>
              <!-- 照片文件路径 -->
              <div class="infoItem">
                  <div class="infoName">
                      照片文件路径
                  </div>
                  <el-input v-model="accurateShoot_accurateFilePath" placeholder="请输入文件路径" size="small" style="width: 230px" />
              </div>
              <!-- 照片文件MD5 -->
              <div class="infoItem">
                  <div class="infoName">
                      照片文件MD5
                  </div>
                  <el-input v-model="accurateShoot_accurateFileMD5" placeholder="请输入MD5值" size="small" style="width: 230px" />
              </div>
              <!-- 照片文件大小 -->
              <div class="infoItem">
                  <div class="infoName">
                      照片文件大小
                  </div>
                  <el-input v-model="accurateShoot_accurateFileSize" placeholder="请输入文件大小" size="small" style="width: 230px" />
              </div>
              <!-- 照片文件后缀 -->
              <div class="infoItem">
                  <div class="infoName">
                      照片文件后缀
                  </div>
                  <el-input v-model="accurateShoot_accurateFileSuffix" placeholder="请输入文件后缀" size="small" style="width: 230px" />
              </div>
              <!-- 光圈大小 -->
              <div class="infoItem">
                  <div class="infoName">
                      光圈大小
                  </div>
                  <el-input v-model="accurateShoot_accurateCameraApertue" placeholder="请输入光圈大小" size="small" style="width: 230px" />
              </div>
              <!-- 环境亮度 -->
              <div class="infoItem">
                  <div class="infoName">
                      环境亮度
                  </div>
                  <el-input v-model="accurateShoot_accurateCameraLuminance" placeholder="请输入环境亮度" size="small" style="width: 230px" />
              </div>
              <!-- 快门时间 -->
              <div class="infoItem">
                  <div class="infoName">
                      快门时间
                  </div>
                  <el-input v-model="accurateShoot_accurateCameraShutterTime" placeholder="请输入快门时间" size="small" style="width: 230px" />
              </div>
              <!-- ISO -->
              <div class="infoItem">
                  <div class="infoName">
                      ISO
                  </div>
                  <el-input v-model="accurateShoot_accurateCameraISO" placeholder="请输入ISO值" size="small" style="width: 230px" />
              </div>
            <el-button type="primary" size="small" style="margin-left:25%;" @click="accurateShootEditFinish()">航点动作设置完成</el-button>
          </div>

          <!-- orientedShoot -->
          <div v-else-if="actionActuatorFunc == 'orientedShoot'">
              <div class="infoName" style="font-size: 15px;color: var(--command-accent);">
                  定向拍摄
              </div>
              <!-- 云台Pitch转动角度 -->
              <div class="infoItem">
                  <div class="infoName">
                      云台Pitch转动角度
                  </div>
                  <el-input v-model="orientedShoot_gimbalPitchRotateAngle" placeholder="请输入角度" size="small" style="width: 230px" />
              </div>
              <!-- 云台Yaw转动角度 -->
              <div class="infoItem">
                  <div class="infoName">
                      云台Yaw转动角度
                  </div>
                  <el-input v-model="orientedShoot_gimbalYawRotateAngle" placeholder="请输入角度" size="small" style="width: 230px" />
              </div>
              <!-- 目标选中框中心坐标 -->
              <div class="infoItem">
                  <div class="infoName">
                      目标选中框中心坐标
                  </div>
                  <div>
                      <el-input v-model="orientedShoot_focusX" placeholder="水平坐标" size="small" style="width: 100px" />
                      <el-input v-model="orientedShoot_focusY" placeholder="竖直坐标" size="small" style="width: 100px" />
                  </div>
              </div>
              <!-- 目标选中框宽高 -->
              <div class="infoItem">
                  <div class="infoName">
                      目标选中框宽高
                  </div>
                  <div>
                      <el-input v-model="orientedShoot_focusRegionWidth" placeholder="宽度" size="small" style="width: 100px" />
                      <el-input v-model="orientedShoot_focusRegionHeight" placeholder="高度" size="small" style="width: 100px" />
                  </div>
              </div>
              <!-- 变焦焦距 -->
              <div class="infoItem">
                  <div class="infoName">
                      变焦焦距
                  </div>
                  <el-input v-model="orientedShoot_focalLength" placeholder="请输入焦距" size="small" style="width: 230px" />
              </div>
              <!-- 飞行器目标偏航角（相对于地理北） -->
              <div class="infoItem">
                  <div class="infoName">
                      飞行器目标偏航角
                  </div>
                  <el-input v-model="orientedShoot_aircraftHeading" placeholder="请输入偏航角" size="small" style="width: 230px" />
              </div>
              <!-- 是否框选精准复拍目标 -->
              <div class="infoItem">
                  <div class="infoName">
                      是否框选精准复拍目标
                  </div>
                  <el-radio-group v-model="orientedShoot_accurateFrameValid">
                      <el-radio :label="1">已框选目标物</el-radio>
                      <el-radio :label="0">未框选目标物</el-radio>
                  </el-radio-group>
              </div>
              <!-- 负载挂载位置 -->
              <div class="infoItem">
                  <div class="infoName">
                      负载挂载位置
                  </div>
                  <el-select v-model="orientedShoot_payloadPositionIndex" placeholder="负载挂载位置选择" size="small" style="width: 230px">
                      <el-option v-for="item in orientedShoot_payloadPositionIndexOptions" :key="item.value" :label="item.label" :value="item.value" />
                  </el-select>
              </div>
              <!-- 拍摄照片存储类型 -->
              <div class="infoItem">
                  <div class="infoName">
                      拍摄照片存储类型
                  </div>
                  <el-checkbox-group v-model="orientedShoot_payloadLensIndex">
                      <el-checkbox label="zoom" /> 变焦镜头
                      <el-checkbox label="wide" /> 广角镜头
                      <el-checkbox label="ir" /> 红外镜头
                      <el-checkbox label="visable" /> 可见光照片
                  </el-checkbox-group>
              </div>
              <!-- 是否使用全局存储类型 -->
              <div class="infoItem">
                  <div class="infoName">
                      是否使用全局存储类型
                  </div>
                  <el-radio-group v-model="orientedShoot_useGlobalPayloadLensIndex">
                      <el-radio :label="0">不使用全局设置</el-radio>
                      <el-radio :label="1">使用全局设置</el-radio>
                  </el-radio-group>
              </div>
              <!-- 目标框角度 -->
              <div class="infoItem">
                  <div class="infoName">
                      目标框角度
                  </div>
                  <el-input v-model="orientedShoot_targetAngle" placeholder="请输入角度" size="small" style="width: 230px" />
              </div>
              <!-- 动作唯一标识 -->
              <div class="infoItem">
                  <div class="infoName">
                      动作唯一标识
                  </div>
                  <el-input v-model="orientedShoot_actionUUID" placeholder="请输入标识" size="small" style="width: 230px" />
              </div>
              <!-- 照片宽度和高度 -->
              <div class="infoItem">
                  <div class="infoName">
                      照片尺寸
                  </div>
                  <div>
                      <el-input v-model="orientedShoot_imageWidth" placeholder="宽度" size="small" style="width: 100px" />
                      <el-input v-model="orientedShoot_imageHeight" placeholder="高度" size="small" style="width: 100px" />
                  </div>
              </div>
              <!-- AF电机位置 -->
              <div class="infoItem">
                  <div class="infoName">
                      AF电机位置
                  </div>
                  <el-input v-model="orientedShoot_AFPos" placeholder="请输入位置" size="small" style="width: 230px" />
              </div>
              <!-- 云台端口号 -->
              <div class="infoItem">
                  <div class="infoName">
                      云台端口号
                  </div>
                  <el-input v-model="orientedShoot_gimbalPort" placeholder="请输入端口号" size="small" style="width: 230px" />
              </div>
              <!-- 相机类型 -->
              <div class="infoItem">
                  <div class="infoName">
                      相机类型
                  </div>
                  <el-select v-model="orientedShoot_orientedCameraType" placeholder="请选择相机类型" size="small" style="width: 230px">
                      <el-option value="52" label="M30双光相机" />
                      <el-option value="53" label="M30T三光相机" />
                      <el-option value="66" label="Mavic 3E 相机" />
                      <el-option value="67" label="Mavic 3T 相机" />
                      <el-option value="80" label="Matrice 3D 相机" />
                      <el-option value="81" label="Matrice 3TD 相机" />
                  </el-select>
              </div>
              <!-- 照片文件路径 -->
              <div class="infoItem">
                  <div class="infoName">
                      照片文件路径
                  </div>
                  <el-input v-model="orientedShoot_orientedFilePath" placeholder="请输入文件路径" size="small" style="width: 230px" />
              </div>
              <!-- 照片文件MD5 -->
              <div class="infoItem">
                  <div class="infoName">
                      照片文件MD5
                  </div>
                  <el-input v-model="orientedShoot_orientedFileMD5" placeholder="请输入MD5值" size="small" style="width: 230px" />
              </div>
              <!-- 照片文件大小 -->
              <div class="infoItem">
                  <div class="infoName">
                      照片文件大小
                  </div>
                  <el-input v-model="orientedShoot_orientedFileSize" placeholder="请输入文件大小" size="small" style="width: 230px" />
              </div>
              <!-- 照片文件后缀 -->
              <div class="infoItem">
                  <div class="infoName">
                      照片文件后缀
                  </div>
                  <el-input v-model="orientedShoot_orientedFileSuffix" placeholder="请输入文件后缀" size="small" style="width: 230px" />
              </div>
              <!-- 光圈大小 -->
              <div class="infoItem">
                  <div class="infoName">
                      光圈大小
                  </div>
                  <el-input v-model="orientedShoot_orientedCameraApertue" placeholder="请输入光圈大小" size="small" style="width: 230px" />
              </div>
              <!-- 环境亮度 -->
              <div class="infoItem">
                  <div class="infoName">
                      环境亮度
                  </div>
                  <el-input v-model="orientedShoot_orientedCameraLuminance" placeholder="请输入环境亮度" size="small" style="width: 230px" />
              </div>
              <!-- 快门时间 -->
              <div class="infoItem">
                  <div class="infoName">
                      快门时间
                  </div>
                  <el-input v-model="orientedShoot_orientedCameraShutterTime" placeholder="请输入快门时间" size="small" style="width: 230px" />
              </div>
              <!-- ISO -->
              <div class="infoItem">
                  <div class="infoName">
                      ISO
                  </div>
                  <el-input v-model="orientedShoot_orientedCameraISO" placeholder="请输入ISO值" size="small" style="width: 230px" />
              </div>
              <!-- 拍照模式 -->
              <div class="infoItem">
                  <div class="infoName">
                      拍照模式
                  </div>
                  <el-select v-model="orientedShoot_orientedPhotoMode" placeholder="请选择拍照模式" size="small" style="width: 230px">
                      <el-option value="normalPhoto" label="普通拍照" />
                      <el-option value="lowLightSmartShooting" label="智能低光拍照" />
                  </el-select>
              </div>
            <el-button type="primary" size="small" style="margin-left:25%;" @click="orientedShootEditFinish()">航点动作设置完成</el-button>
          </div>

          <!-- gimbalEvenlyRotate -->
          <div v-else-if="actionActuatorFunc == 'gimbalEvenlyRotate'">
              <div class="infoName" style="font-size: 15px;color: var(--command-accent);">
                  云台均匀转动
              </div>
              <!-- 云台Pitch转动角度 -->
              <div class="infoItem">
                  <div class="infoName">
                      云台Pitch转动角度
                  </div>
                  <el-input v-model="gimbalEvenlyRotate_gimbalPitchRotateAngle" placeholder="请输入角度" size="small" style="width: 230px" />
              </div>
              <!-- 负载挂载位置 -->
              <div class="infoItem">
                  <div class="infoName">
                      负载挂载位置
                  </div>
                  <el-select v-model="gimbalEvenlyRotate_payloadPositionIndex" placeholder="负载挂载位置选择" size="small" style="width: 230px">
                      <el-option v-for="item in gimbalEvenlyRotate_payloadPositionIndexOptions" :key="item.value" :label="item.label" :value="item.value" />
                  </el-select>
              </div>
            <el-button type="primary" size="small" style="margin-left:25%;" @click="gimbalEvenlyRotateEditFinish()">航点动作设置完成</el-button>
          </div>

          <!-- panoShot -->
          <div v-else-if="actionActuatorFunc == 'panoShot'">
            <div class="infoName" style="font-size: 15px;color: var(--command-accent);">
                全景拍照
            </div>
            <!-- 负载挂载位置 -->
            <div class="infoItem">
                <div class="infoName">
                    负载挂载位置
                </div>
                <el-select v-model="panoShot_payloadPositionIndex" placeholder="负载挂载位置选择" size="small" style="width: 230px">
                    <el-option v-for="item in panoShot_payloadPositionIndexOptions" :key="item.value" :label="item.label" :value="item.value" />
                </el-select>
            </div>
            <!-- 拍摄照片存储类型 -->
            <div class="infoItem">
                <div class="infoName">
                    拍摄照片存储类型
                </div>
                <el-checkbox-group v-model="panoShot_payloadLensIndex">
                    <el-checkbox label="zoom" /> 变焦镜头
                    <el-checkbox label="wide" /> 广角镜头
                    <el-checkbox label="ir" /> 红外镜头
                    <el-checkbox label="narrow_band" /> 窄带镜头
                    <el-checkbox label="visable" /> 可见光照片
                </el-checkbox-group>
            </div>
              <!-- 是否使用全局存储类型 -->
              <div class="infoItem">
                  <div class="infoName">
                      是否使用全局存储类型
                  </div>
                  <el-radio-group v-model="panoShot_useGlobalPayloadLensIndex">
                      <el-radio :label="0">不使用全局设置</el-radio>
                      <el-radio :label="1">使用全局设置</el-radio>
                  </el-radio-group>
              </div>
              <!-- 全景拍照模式 -->
              <div class="infoItem">
                  <div class="infoName">
                      全景拍照模式
                  </div>
                  <el-select v-model="panoShot_panoShotSubMode" placeholder="请选择全景模式" size="small" style="width: 230px">
                      <el-option value="panoShot_360" label="全景模式" />
                  </el-select>
              </div>
            <el-button type="primary" size="small" style="margin-left:25%;" @click="panoShotEditFinish()">航点动作设置完成</el-button>
          </div>

          <!-- recordPointCloud -->
          <div v-else-if="actionActuatorFunc == 'recordPointCloud'">
              <div class="infoName" style="font-size: 15px;color: var(--command-accent);">
                  点云录制
              </div>
              <!-- 负载挂载位置 -->
              <div class="infoItem">
                  <div class="infoName">
                      负载挂载位置
                  </div>
                  <el-select v-model="recordPointCloud_payloadPositionIndex" placeholder="负载挂载位置选择" size="small" style="width: 230px">
                      <el-option v-for="item in recordPointCloud_payloadPositionIndexOptions" :key="item.value" :label="item.label" :value="item.value" />
                  </el-select>
              </div>
              <!-- 点云操作 -->
              <div class="infoItem">
                  <div class="infoName">
                      点云操作
                  </div>
                  <el-select v-model="recordPointCloud_recordPointCloudOperate" placeholder="请选择点云操作" size="small" style="width: 230px">
                      <el-option value="startRecord" label="开始点云录制" />
                      <el-option value="pauseRecord" label="暂停点云录制" />
                      <el-option value="resumeRecord" label="继续点云录制" />
                      <el-option value="stopRecord" label="结束点云录制" />
                  </el-select>
              </div>
            <el-button type="primary" size="small" style="margin-left:25%;" @click="recordPointCloudEditFinish()">航点动作设置完成</el-button>
          </div>
        </div>
</template>

<style scoped >
.routeInfo{
  position: relative;
  margin-left: 5px;
  margin-top: 15px;
  padding: 5px;
  width: 100%;
  border-radius:5px;
  overflow-y: auto;
}
.infoItem {
    padding: 5px;
    border-radius: 6px;
    box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
    flex: 1;
    min-width: 50px;
}
.infoName{
    font-size: 12px;
    color: var(--command-text);
    text-align: left;
    margin-bottom: 4px;
    font-weight: bold;
}
.overlap-name{
    font-size: 12px;
    color: var(--command-text);
    text-align: left;
    margin-bottom: 4px;
    font-weight: bold;
}
</style>