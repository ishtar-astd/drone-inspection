<script setup>
import { DRONE_TYPE } from '@/types/device'
import useLineStore from '@/store/editOrOnduty/line'

defineProps({ section: String })
const line = useLineStore()
line.globalRouteHeight ||= 100
line.globalRTHHeight ||= 20
line.takeOffSecurityHeight ||= 20
line.globalTransitionalSpeed ||= 1
line.actionTriggerParam ||= 1
line.actionActuatorFunc ||= 'takePhoto'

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
const heightModeOptions = [
  {
    value: 'absolute',
    label: '绝对高度'
  },
  {
    value: 'relative',
    label: '相对高度'
  }
]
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
const cameraPitchModeOptions = [
  {
    value: 'usePointSetting',
    label: '依照每个航点设置'
  },
  {
    value: 'manual',
    label: '手动控制'
  }
]
const finishActionOptions = [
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
const flyToWaylineModeOptions = [
  {
    value: 'safely',
    label: '安全模式'
  },
  {
    value: 'pointToPoint',
    label: '倾斜起飞模式'
  },
]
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
const actionTriggerTypeOptions = [
  {
    value: 'reachPoint',
    label: '到达航点时执行'
  },
  {
    value: 'betweenAdjacentPoints',
    label: '航段触发，均匀转云台'
  },
  {
    value: 'multipleTiming',
    label: '等时触发'
  },
  {
    value: 'multipleDistance',
    label: '等距触发'
  }
]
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

const flightFields = [
  ['droneType', '飞行器型号', droneTypeOptions],
  ['heightMode', '高度模式', heightModeOptions],
]
const ranges = [
  ['globalRouteHeight', '全局航线高度', 'm', 20, 120],
  ['takeOffSecurityHeight', '安全起飞高度', 'm', 20, 120],
  ['globalRTHHeight', '全局返航高度', 'm', 20, 120],
  ['globalTransitionalSpeed', '过渡速度', 'm/s', 1, 15],
]
const advanced = [
  ['dronePayLoad', '负载', dronePayLoadOptions],
  ['flyToWaylineMode', '飞向首航点模式', flyToWaylineModeOptions],
  ['finishAction', '完成动作', finishActionOptions],
  ['exitOnRCLost', '失控后航线处理', exitOnRCLostOptions],
  ['lostAction', '失控动作', lostActionOptions],
  ['yawValue', '飞行器偏航模式', yawOptions],
  ['waypointHeadingPathMode', '偏航转动方向', waypointHeadingPathModeOptions],
  ['cameraPitchMode', '云台俯仰控制', cameraPitchModeOptions],
  ['globalWaypointTurnMode', '航点转弯模式', globalWaypointTurnModeOptions],
  ['globalUseStraightLine', '航段轨迹', globalUseStraightLineOptions],
]
const inheritance = [
  ['isUseGlobalHeight','使用全局航高'], ['isUseGlobalSpeed','使用全局速度'],
  ['isUseGlobalHeadingParam','使用全局偏航参数'], ['isUseGlobalWaypointTurnMode','使用全局转弯模式']
]
const lenses = [['ir','红外'],['wide','广角'],['zoom','变焦'],['visable','可见光']]
</script>

<template>
  <div class="routeInfo">
    <section v-show="section==='flight'">
      <div v-for="[key,label,options] in flightFields" :key="key" class="setting">
        <span>{{ label }}</span>
        <el-select v-model="line[key]" :aria-label="label" popper-class="command-controls"
          :placeholder="key==='droneType' ? '请选择机型' : '相对高度'">
          <el-option v-for="item in options" :key="item.value" v-bind="item"/>
        </el-select>
      </div>
      <div v-for="[key,label,unit,min,max] in ranges" :key="key" class="range">
        <div class="setting">
          <span>{{ label }} <small>{{ unit }}</small></span>
          <el-input-number v-model="line[key]" size="small" :min="min" :max="max" :aria-label="label"
            :precision="0" value-on-clear="min"/>
        </div>
        <el-slider v-model="line[key]" :min="min" :max="max" :aria-label="label" :show-tooltip="false" size="small"/>
      </div>
      <details>
        <summary>高级航线参数</summary>
        <div v-for="[key,label,options] in advanced" :key="key" class="infoItem">
          <div class="infoName">{{ label }}</div>
          <el-select v-model="line[key]" :aria-label="label" popper-class="command-controls" placeholder="请选择">
            <el-option v-for="item in options" :key="item.value" v-bind="item"/>
          </el-select>
        </div>
        <div v-for="[key,label] in inheritance" :key="key" class="setting">
          <span>{{ label }}</span><el-switch v-model="line[key]" :aria-label="label"/>
        </div>
        <div class="infoItem">
          <div class="infoName">云台俯仰角（°）</div>
          <el-slider v-model="line.gimbalPitchAngle" :min="-90" :max="90" show-input size="small"/>
        </div>
      </details>
    </section>
    <section v-show="section==='action'">
      <div class="setting">
        <span>航点动作</span>
        <el-select v-model="line.actionActuatorFunc" aria-label="航点动作类型" popper-class="command-controls">
          <el-option v-for="item in actionActuatorFuncOptions" :key="item.value" v-bind="item"/>
        </el-select>
      </div>
      <div class="setting">
        <span>触发方式</span>
        <el-select v-model="line.actionTriggerType" aria-label="动作触发器类型" placeholder="请选择触发方式" popper-class="command-controls">
          <el-option v-for="item in actionTriggerTypeOptions" :key="item.value" v-bind="item"/>
        </el-select>
      </div>
      <div class="setting" v-if="['multipleTiming','multipleDistance'].includes(line.actionTriggerType)">
        <span>{{ line.actionTriggerType === 'multipleTiming' ? '时间间隔（s）' : '距离间隔（m）' }}</span>
        <el-input-number v-model="line.actionTriggerParam" :min="1" :max="10" size="small"/>
      </div>
      <div v-if="line.actionActuatorFunc === 'takePhoto'">
        <h3>航点拍摄</h3>
        <div class="setting">
          <span>负载挂载位置</span>
          <el-select v-model="line.payloadPositionIndex" placeholder="请选择挂载位置" popper-class="command-controls">
            <el-option v-for="item in dronePayLoadOptions" :key="item.value" v-bind="item"/>
          </el-select>
        </div>
        <div class="setting">
          <span>照片文件后缀</span>
          <el-input v-model="line.fileSuffixInput" placeholder="选填"/>
        </div>
        <div class="infoItem">
          <div class="infoName">镜头选择</div>
          <el-checkbox-group v-model="line.photoDroneList" aria-label="镜头选择">
            <el-checkbox v-for="[key,label] in lenses" :key="key" :value="key" :label="label + '镜头'"/>
          </el-checkbox-group>
        </div>
        <div class="setting">
          <span>使用全局存储类型</span>
          <el-switch v-model="line.isUseGlobalStorageType" :active-value="1" :inactive-value="0"/>
        </div>
      </div>
      <!-- startRecord -->
      <div v-else-if="line.actionActuatorFunc === 'startRecord'">
        <div class="infoItem">
          <div class="infoName">
            负载挂载位置
          </div>
          <el-select popper-class="command-controls"
              v-model="line.startRecord_payloadPositionIndex"
              placeholder="负载挂载位置选择"
              size="small"
              >
              <el-option
                  v-for="item in dronePayLoadOptions"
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
            <el-input v-model="line.startRecord_fileSuffixInput" size="small" />
        </div>
        <!-- 镜头选择 -->
        <div class="infoItem">
          <div class="infoName">
                镜头选择
          </div>
          <el-checkbox-group v-model="line.startRecord_photoDroneList" :min="0" :max="4">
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
            <el-select popper-class="command-controls"
                v-model="line.startRecord_isUseGlobalStorageType"
                placeholder="是否使用全局存储类型"
                size="small"
                >
                <el-option
                    v-for="item in [{value: 0, label: '否'},{value: 1, label: '是'}]"
                    :key="item.value"
                    :label="item.label"
                    :value="item.value"
                />
            </el-select>
        </div>
      </div>
      <!-- stopRecord -->
      <div v-else-if="line.actionActuatorFunc === 'stopRecord'">
        <div class="infoItem">
          <div class="infoName">
            负载挂载位置
          </div>
          <el-select popper-class="command-controls"
              v-model="line.stopRecord_payloadPositionIndex"
              placeholder="负载挂载位置选择"
              size="small"
              >
              <el-option
                  v-for="item in dronePayLoadOptions"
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
          <el-checkbox-group v-model="line.stopRecord_photoDroneList" :min="0" :max="4">
                <el-checkbox label="红外镜头" value="ir" />
                <el-checkbox label="广角镜头" value="wide" />
                <el-checkbox label="变焦镜头" value="zoom" />
                <el-checkbox label="可见光镜头" value="visable" />
            </el-checkbox-group>
        </div>
      </div>
      <!-- focus -->
      <div v-else-if="line.actionActuatorFunc === 'focus'">
        <!-- 负载挂载位置 -->
        <div class="infoItem">
            <div class="infoName">
                负载挂载位置
            </div>
            <el-select popper-class="command-controls" v-model="line.focus_payloadPositionIndex" placeholder="负载挂载位置选择" size="small" >
                <el-option v-for="item in dronePayLoadOptions" :key="item.value" :label="item.label" :value="item.value" />
            </el-select>
        </div>
        <!-- 是否点对焦 -->
        <div class="infoItem">
            <div class="infoName">
                是否点对焦
            </div>
            <el-radio-group v-model="line.focus_isPointFocus">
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
                <el-input v-model="line.focus_focusX" placeholder="X轴坐标" size="small" style="width: 100px" />
                <el-input v-model="line.focus_focusY" placeholder="Y轴坐标" size="small" style="width: 100px" />
            </div>
        </div>
        <!-- 对焦区域宽度比和高度比 -->
        <div class="infoItem" v-if="line.focus_isPointFocus === 0">
            <div class="infoName">
                对焦区域大小
            </div>
            <div>
                <el-input v-model="line.focus_focusRegionWidth" placeholder="宽度比" size="small" style="width: 100px" />
                <el-input v-model="line.focus_focusRegionHeight" placeholder="高度比" size="small" style="width: 100px" />
            </div>
        </div>
        <!-- 是否无穷远对焦 -->
        <div class="infoItem">
            <div class="infoName">
                是否无穷远对焦
            </div>
            <el-radio-group v-model="line.focus_isInfiniteFocus">
                <el-radio :label="0">非无穷远对焦</el-radio>
                <el-radio :label="1">无穷远对焦</el-radio>
            </el-radio-group>
        </div>
      </div>
      <!-- zoom -->
      <div v-else-if="line.actionActuatorFunc === 'zoom'">
        <!-- 负载挂载位置 -->
        <div class="infoItem">
            <div class="infoName">
                负载挂载位置
            </div>
            <el-select popper-class="command-controls" v-model="line.zoom_payloadPositionIndex" placeholder="负载挂载位置选择" size="small" >
                <el-option v-for="item in dronePayLoadOptions" :key="item.value" :label="item.label" :value="item.value" />
            </el-select>
        </div>
        <!-- 变焦焦距 -->
        <div class="infoItem">
            <div class="infoName">
                变焦焦距
            </div>
            <el-input v-model="line.zoom_focalLength" placeholder="请输入焦距" size="small"  />
        </div>
      </div>
      <!-- customDirName -->
      <div v-else-if="line.actionActuatorFunc === 'customDirName'">
        <!-- 负载挂载位置 -->
        <div class="infoItem">
            <div class="infoName">
                负载挂载位置
            </div>
            <el-select popper-class="command-controls" v-model="line.customDirName_payloadPositionIndex" placeholder="负载挂载位置选择" size="small" >
                <el-option v-for="item in dronePayLoadOptions" :key="item.value" :label="item.label" :value="item.value" />
            </el-select>
        </div>
        <!-- 新文件夹的名称 -->
        <div class="infoItem">
            <div class="infoName">
                新文件夹的名称
            </div>
            <el-input v-model="line.customDirName_directoryName" placeholder="请输入文件夹名称" size="small"  />
        </div>
      </div>
      <!-- gimbalRotate -->
      <div v-else-if="line.actionActuatorFunc === 'gimbalRotate'">
          <!-- 负载挂载位置 -->
          <div class="infoItem">
              <div class="infoName">
                  负载挂载位置
              </div>
              <el-select popper-class="command-controls" v-model="line.gimbalRotate_payloadPositionIndex" placeholder="负载挂载位置选择" size="small" >
                  <el-option v-for="item in dronePayLoadOptions" :key="item.value" :label="item.label" :value="item.value" />
              </el-select>
          </div>
          <!-- 云台偏航角转动坐标系 -->
          <div class="infoItem">
              <div class="infoName">
                  云台偏航角转动坐标系
              </div>
              <el-select popper-class="command-controls" v-model="line.gimbalRotate_gimbalHeadingYawBase" placeholder="请选择坐标系" size="small" >
                  <el-option value="north" label="相对地理北" />
              </el-select>
          </div>
          <!-- 云台转动模式 -->
          <div class="infoItem">
              <div class="infoName">
                  云台转动模式
              </div>
              <el-select popper-class="command-controls" v-model="line.gimbalRotate_gimbalRotateMode" placeholder="请选择转动模式" size="small" >
                  <el-option value="absoluteAngle" label="绝对角度" />
              </el-select>
          </div>
          <!-- 云台Pitch转动 -->
          <div class="infoItem">
              <div class="infoName">
                  云台Pitch转动
              </div>
              <div>
                  <el-checkbox v-model="line.gimbalRotate_gimbalPitchRotateEnable" label="使能" />
                  <el-input v-model="line.gimbalRotate_gimbalPitchRotateAngle" placeholder="转动角度" size="small" style="width: 100px" />
              </div>
          </div>
          <!-- 云台Roll转动 -->
          <div class="infoItem">
              <div class="infoName">
                  云台Roll转动
              </div>
              <div>
                  <el-checkbox v-model="line.gimbalRotate_gimbalRollRotateEnable" label="使能" />
                  <el-input v-model="line.gimbalRotate_gimbalRollRotateAngle" placeholder="转动角度" size="small" style="width: 100px" />
              </div>
          </div>
          <!-- 云台Yaw转动 -->
          <div class="infoItem">
              <div class="infoName">
                  云台Yaw转动
              </div>
              <div>
                  <el-checkbox v-model="line.gimbalRotate_gimbalYawRotateEnable" label="使能" />
                  <el-input v-model="line.gimbalRotate_gimbalYawRotateAngle" placeholder="转动角度" size="small" style="width: 100px" />
              </div>
          </div>
          <!-- 云台转动时间 -->
          <div class="infoItem">
              <div class="infoName">
                  云台转动时间
              </div>
              <div>
                  <el-checkbox v-model="line.gimbalRotate_gimbalRotateTimeEnable" label="使能" />
                  <el-input v-model="line.gimbalRotate_gimbalRotateTime" placeholder="完成转动用时" size="small" style="width: 100px" />
              </div>
          </div>
      </div>
      <!-- rotateYaw -->
      <div v-else-if="line.actionActuatorFunc === 'rotateYaw'">
          <!-- 飞行器目标偏航角（相对于地理北） -->
          <div class="infoItem">
              <div class="infoName">
                  飞行器目标偏航角
              </div>
              <el-input v-model="line.rotateYaw_aircraftHeading" placeholder="请输入偏航角" size="small"  />
          </div>
          <!-- 飞行器偏航角转动模式 -->
          <div class="infoItem">
              <div class="infoName">
                  飞行器偏航角转动模式
              </div>
              <el-select popper-class="command-controls" v-model="line.rotateYaw_aircraftPathMode" placeholder="请选择转动模式" size="small" >
                  <el-option value="clockwise" label="顺时针旋转" />
                  <el-option value="counterClockwise" label="逆时针旋转" />
              </el-select>
          </div>
      </div>
      <!-- hover -->
      <div v-else-if="line.actionActuatorFunc === 'hover'">
          <!-- 飞行器悬停等待时间 -->
          <div class="infoItem">
              <div class="infoName">
                  飞行器悬停等待时间
              </div>
              <el-input v-model="line.hover_hoverTime" placeholder="请输入等待时间" size="small"  />
          </div>
      </div>
      <!-- accurateShoot -->
      <div v-else-if="line.actionActuatorFunc === 'accurateShoot'">
          <!-- 云台Pitch转动角度 -->
          <div class="infoItem">
              <div class="infoName">
                  云台Pitch转动角度
              </div>
              <el-input v-model="line.accurateShoot_gimbalPitchRotateAngle" placeholder="请输入角度" size="small"  />
          </div>
          <!-- 云台Yaw转动角度 -->
          <div class="infoItem">
              <div class="infoName">
                  云台Yaw转动角度
              </div>
              <el-input v-model="line.accurateShoot_gimbalYawRotateAngle" placeholder="请输入角度" size="small"  />
          </div>
          <!-- 目标选中框中心坐标 -->
          <div class="infoItem">
              <div class="infoName">
                  目标选中框中心坐标
              </div>
              <div>
                  <el-input v-model="line.accurateShoot_focusX" placeholder="水平坐标" size="small" style="width: 100px" />
                  <el-input v-model="line.accurateShoot_focusY" placeholder="竖直坐标" size="small" style="width: 100px" />
              </div>
          </div>
          <!-- 目标选中框宽高 -->
          <div class="infoItem">
              <div class="infoName">
                  目标选中框宽高
              </div>
              <div>
                  <el-input v-model="line.accurateShoot_focusRegionWidth" placeholder="宽度" size="small" style="width: 100px" />
                  <el-input v-model="line.accurateShoot_focusRegionHeight" placeholder="高度" size="small" style="width: 100px" />
              </div>
          </div>
          <!-- 变焦焦距 -->
          <div class="infoItem">
              <div class="infoName">
                  变焦焦距
              </div>
              <el-input v-model="line.accurateShoot_focalLength" placeholder="请输入焦距" size="small"  />
          </div>
          <!-- 飞行器目标偏航角（相对于地理北） -->
          <div class="infoItem">
              <div class="infoName">
                  飞行器目标偏航角
              </div>
              <el-input v-model="line.accurateShoot_aircraftHeading" placeholder="请输入偏航角" size="small"  />
          </div>
          <!-- 是否框选精准复拍目标 -->
          <div class="infoItem">
              <div class="infoName">
                  是否框选精准复拍目标
              </div>
              <el-radio-group v-model="line.accurateShoot_accurateFrameValid">
                  <el-radio :label="1">已框选目标物</el-radio>
                  <el-radio :label="0">未框选目标物</el-radio>
              </el-radio-group>
          </div>
          <!-- 负载挂载位置 -->
          <div class="infoItem">
              <div class="infoName">
                  负载挂载位置
              </div>
              <el-select popper-class="command-controls" v-model="line.accurateShoot_payloadPositionIndex" placeholder="负载挂载位置选择" size="small" >
                  <el-option v-for="item in dronePayLoadOptions" :key="item.value" :label="item.label" :value="item.value" />
              </el-select>
          </div>
          <!-- 拍摄照片存储类型 -->
          <div class="infoItem">
              <div class="infoName">
                  拍摄照片存储类型
              </div>
              <el-checkbox-group v-model="line.accurateShoot_payloadLensIndex">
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
              <el-radio-group v-model="line.accurateShoot_useGlobalPayloadLensIndex">
                  <el-radio :label="0">不使用全局设置</el-radio>
                  <el-radio :label="1">使用全局设置</el-radio>
              </el-radio-group>
          </div>
          <!-- 目标框角度 -->
          <div class="infoItem">
              <div class="infoName">
                  目标框角度
              </div>
              <el-input v-model="line.accurateShoot_targetAngle" placeholder="请输入角度" size="small"  />
          </div>
          <!-- 照片宽度和高度 -->
          <div class="infoItem">
              <div class="infoName">
                  照片尺寸
              </div>
              <div>
                  <el-input v-model="line.accurateShoot_imageWidth" placeholder="宽度" size="small" style="width: 100px" />
                  <el-input v-model="line.accurateShoot_imageHeight" placeholder="高度" size="small" style="width: 100px" />
              </div>
          </div>
          <!-- AF电机位置 -->
          <div class="infoItem">
              <div class="infoName">
                  AF电机位置
              </div>
              <el-input v-model="line.accurateShoot_AFPos" placeholder="请输入位置" size="small"  />
          </div>
          <!-- 云台端口号 -->
          <div class="infoItem">
              <div class="infoName">
                  云台端口号
              </div>
              <el-input v-model="line.accurateShoot_gimbalPort" placeholder="请输入端口号" size="small"  />
          </div>
          <!-- 相机类型 -->
          <div class="infoItem">
              <div class="infoName">
                  相机类型
              </div>
              <el-select popper-class="command-controls" v-model="line.accurateShoot_accurateCameraType" placeholder="请选择相机类型" size="small" >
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
              <el-input v-model="line.accurateShoot_accurateFilePath" placeholder="请输入文件路径" size="small"  />
          </div>
          <!-- 照片文件MD5 -->
          <div class="infoItem">
              <div class="infoName">
                  照片文件MD5
              </div>
              <el-input v-model="line.accurateShoot_accurateFileMD5" placeholder="请输入MD5值" size="small"  />
          </div>
          <!-- 照片文件大小 -->
          <div class="infoItem">
              <div class="infoName">
                  照片文件大小
              </div>
              <el-input v-model="line.accurateShoot_accurateFileSize" placeholder="请输入文件大小" size="small"  />
          </div>
          <!-- 照片文件后缀 -->
          <div class="infoItem">
              <div class="infoName">
                  照片文件后缀
              </div>
              <el-input v-model="line.accurateShoot_accurateFileSuffix" placeholder="请输入文件后缀" size="small"  />
          </div>
          <!-- 光圈大小 -->
          <div class="infoItem">
              <div class="infoName">
                  光圈大小
              </div>
              <el-input v-model="line.accurateShoot_accurateCameraApertue" placeholder="请输入光圈大小" size="small"  />
          </div>
          <!-- 环境亮度 -->
          <div class="infoItem">
              <div class="infoName">
                  环境亮度
              </div>
              <el-input v-model="line.accurateShoot_accurateCameraLuminance" placeholder="请输入环境亮度" size="small"  />
          </div>
          <!-- 快门时间 -->
          <div class="infoItem">
              <div class="infoName">
                  快门时间
              </div>
              <el-input v-model="line.accurateShoot_accurateCameraShutterTime" placeholder="请输入快门时间" size="small"  />
          </div>
          <!-- ISO -->
          <div class="infoItem">
              <div class="infoName">
                  ISO
              </div>
              <el-input v-model="line.accurateShoot_accurateCameraISO" placeholder="请输入ISO值" size="small"  />
          </div>
      </div>
      <!-- orientedShoot -->
      <div v-else-if="line.actionActuatorFunc === 'orientedShoot'">
          <!-- 云台Pitch转动角度 -->
          <div class="infoItem">
              <div class="infoName">
                  云台Pitch转动角度
              </div>
              <el-input v-model="line.orientedShoot_gimbalPitchRotateAngle" placeholder="请输入角度" size="small"  />
          </div>
          <!-- 云台Yaw转动角度 -->
          <div class="infoItem">
              <div class="infoName">
                  云台Yaw转动角度
              </div>
              <el-input v-model="line.orientedShoot_gimbalYawRotateAngle" placeholder="请输入角度" size="small"  />
          </div>
          <!-- 目标选中框中心坐标 -->
          <div class="infoItem">
              <div class="infoName">
                  目标选中框中心坐标
              </div>
              <div>
                  <el-input v-model="line.orientedShoot_focusX" placeholder="水平坐标" size="small" style="width: 100px" />
                  <el-input v-model="line.orientedShoot_focusY" placeholder="竖直坐标" size="small" style="width: 100px" />
              </div>
          </div>
          <!-- 目标选中框宽高 -->
          <div class="infoItem">
              <div class="infoName">
                  目标选中框宽高
              </div>
              <div>
                  <el-input v-model="line.orientedShoot_focusRegionWidth" placeholder="宽度" size="small" style="width: 100px" />
                  <el-input v-model="line.orientedShoot_focusRegionHeight" placeholder="高度" size="small" style="width: 100px" />
              </div>
          </div>
          <!-- 变焦焦距 -->
          <div class="infoItem">
              <div class="infoName">
                  变焦焦距
              </div>
              <el-input v-model="line.orientedShoot_focalLength" placeholder="请输入焦距" size="small"  />
          </div>
          <!-- 飞行器目标偏航角（相对于地理北） -->
          <div class="infoItem">
              <div class="infoName">
                  飞行器目标偏航角
              </div>
              <el-input v-model="line.orientedShoot_aircraftHeading" placeholder="请输入偏航角" size="small"  />
          </div>
          <!-- 是否框选精准复拍目标 -->
          <div class="infoItem">
              <div class="infoName">
                  是否框选精准复拍目标
              </div>
              <el-radio-group v-model="line.orientedShoot_accurateFrameValid">
                  <el-radio :label="1">已框选目标物</el-radio>
                  <el-radio :label="0">未框选目标物</el-radio>
              </el-radio-group>
          </div>
          <!-- 负载挂载位置 -->
          <div class="infoItem">
              <div class="infoName">
                  负载挂载位置
              </div>
              <el-select popper-class="command-controls" v-model="line.orientedShoot_payloadPositionIndex" placeholder="负载挂载位置选择" size="small" >
                  <el-option v-for="item in dronePayLoadOptions" :key="item.value" :label="item.label" :value="item.value" />
              </el-select>
          </div>
          <!-- 拍摄照片存储类型 -->
          <div class="infoItem">
              <div class="infoName">
                  拍摄照片存储类型
              </div>
              <el-checkbox-group v-model="line.orientedShoot_payloadLensIndex">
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
              <el-radio-group v-model="line.orientedShoot_useGlobalPayloadLensIndex">
                  <el-radio :label="0">不使用全局设置</el-radio>
                  <el-radio :label="1">使用全局设置</el-radio>
              </el-radio-group>
          </div>
          <!-- 目标框角度 -->
          <div class="infoItem">
              <div class="infoName">
                  目标框角度
              </div>
              <el-input v-model="line.orientedShoot_targetAngle" placeholder="请输入角度" size="small"  />
          </div>
          <!-- 动作唯一标识 -->
          <div class="infoItem">
              <div class="infoName">
                  动作唯一标识
              </div>
              <el-input v-model="line.orientedShoot_actionUUID" placeholder="请输入标识" size="small"  />
          </div>
          <!-- 照片宽度和高度 -->
          <div class="infoItem">
              <div class="infoName">
                  照片尺寸
              </div>
              <div>
                  <el-input v-model="line.orientedShoot_imageWidth" placeholder="宽度" size="small" style="width: 100px" />
                  <el-input v-model="line.orientedShoot_imageHeight" placeholder="高度" size="small" style="width: 100px" />
              </div>
          </div>
          <!-- AF电机位置 -->
          <div class="infoItem">
              <div class="infoName">
                  AF电机位置
              </div>
              <el-input v-model="line.orientedShoot_AFPos" placeholder="请输入位置" size="small"  />
          </div>
          <!-- 云台端口号 -->
          <div class="infoItem">
              <div class="infoName">
                  云台端口号
              </div>
              <el-input v-model="line.orientedShoot_gimbalPort" placeholder="请输入端口号" size="small"  />
          </div>
          <!-- 相机类型 -->
          <div class="infoItem">
              <div class="infoName">
                  相机类型
              </div>
              <el-select popper-class="command-controls" v-model="line.orientedShoot_orientedCameraType" placeholder="请选择相机类型" size="small" >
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
              <el-input v-model="line.orientedShoot_orientedFilePath" placeholder="请输入文件路径" size="small"  />
          </div>
          <!-- 照片文件MD5 -->
          <div class="infoItem">
              <div class="infoName">
                  照片文件MD5
              </div>
              <el-input v-model="line.orientedShoot_orientedFileMD5" placeholder="请输入MD5值" size="small"  />
          </div>
          <!-- 照片文件大小 -->
          <div class="infoItem">
              <div class="infoName">
                  照片文件大小
              </div>
              <el-input v-model="line.orientedShoot_orientedFileSize" placeholder="请输入文件大小" size="small"  />
          </div>
          <!-- 照片文件后缀 -->
          <div class="infoItem">
              <div class="infoName">
                  照片文件后缀
              </div>
              <el-input v-model="line.orientedShoot_orientedFileSuffix" placeholder="请输入文件后缀" size="small"  />
          </div>
          <!-- 光圈大小 -->
          <div class="infoItem">
              <div class="infoName">
                  光圈大小
              </div>
              <el-input v-model="line.orientedShoot_orientedCameraApertue" placeholder="请输入光圈大小" size="small"  />
          </div>
          <!-- 环境亮度 -->
          <div class="infoItem">
              <div class="infoName">
                  环境亮度
              </div>
              <el-input v-model="line.orientedShoot_orientedCameraLuminance" placeholder="请输入环境亮度" size="small"  />
          </div>
          <!-- 快门时间 -->
          <div class="infoItem">
              <div class="infoName">
                  快门时间
              </div>
              <el-input v-model="line.orientedShoot_orientedCameraShutterTime" placeholder="请输入快门时间" size="small"  />
          </div>
          <!-- ISO -->
          <div class="infoItem">
              <div class="infoName">
                  ISO
              </div>
              <el-input v-model="line.orientedShoot_orientedCameraISO" placeholder="请输入ISO值" size="small"  />
          </div>
          <!-- 拍照模式 -->
          <div class="infoItem">
              <div class="infoName">
                  拍照模式
              </div>
              <el-select popper-class="command-controls" v-model="line.orientedShoot_orientedPhotoMode" placeholder="请选择拍照模式" size="small" >
                  <el-option value="normalPhoto" label="普通拍照" />
                  <el-option value="lowLightSmartShooting" label="智能低光拍照" />
              </el-select>
          </div>
      </div>
      <!-- gimbalEvenlyRotate -->
      <div v-else-if="line.actionActuatorFunc === 'gimbalEvenlyRotate'">
          <!-- 云台Pitch转动角度 -->
          <div class="infoItem">
              <div class="infoName">
                  云台Pitch转动角度
              </div>
              <el-input v-model="line.gimbalEvenlyRotate_gimbalPitchRotateAngle" placeholder="请输入角度" size="small"  />
          </div>
          <!-- 负载挂载位置 -->
          <div class="infoItem">
              <div class="infoName">
                  负载挂载位置
              </div>
              <el-select popper-class="command-controls" v-model="line.gimbalEvenlyRotate_payloadPositionIndex" placeholder="负载挂载位置选择" size="small" >
                  <el-option v-for="item in dronePayLoadOptions" :key="item.value" :label="item.label" :value="item.value" />
              </el-select>
          </div>
      </div>
      <!-- panoShot -->
      <div v-else-if="line.actionActuatorFunc === 'panoShot'">
        <!-- 负载挂载位置 -->
        <div class="infoItem">
            <div class="infoName">
                负载挂载位置
            </div>
            <el-select popper-class="command-controls" v-model="line.panoShot_payloadPositionIndex" placeholder="负载挂载位置选择" size="small" >
                <el-option v-for="item in dronePayLoadOptions" :key="item.value" :label="item.label" :value="item.value" />
            </el-select>
        </div>
        <!-- 拍摄照片存储类型 -->
        <div class="infoItem">
            <div class="infoName">
                拍摄照片存储类型
            </div>
            <el-checkbox-group v-model="line.panoShot_payloadLensIndex">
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
              <el-radio-group v-model="line.panoShot_useGlobalPayloadLensIndex">
                  <el-radio :label="0">不使用全局设置</el-radio>
                  <el-radio :label="1">使用全局设置</el-radio>
              </el-radio-group>
          </div>
          <!-- 全景拍照模式 -->
          <div class="infoItem">
              <div class="infoName">
                  全景拍照模式
              </div>
              <el-select popper-class="command-controls" v-model="line.panoShot_panoShotSubMode" placeholder="请选择全景模式" size="small" >
                  <el-option value="panoShot_360" label="全景模式" />
              </el-select>
          </div>
      </div>
      <!-- recordPointCloud -->
      <div v-else-if="line.actionActuatorFunc === 'recordPointCloud'">
          <!-- 负载挂载位置 -->
          <div class="infoItem">
              <div class="infoName">
                  负载挂载位置
              </div>
              <el-select popper-class="command-controls" v-model="line.recordPointCloud_payloadPositionIndex" placeholder="负载挂载位置选择" size="small" >
                  <el-option v-for="item in dronePayLoadOptions" :key="item.value" :label="item.label" :value="item.value" />
              </el-select>
          </div>
          <!-- 点云操作 -->
          <div class="infoItem">
              <div class="infoName">
                  点云操作
              </div>
              <el-select popper-class="command-controls" v-model="line.recordPointCloud_recordPointCloudOperate" placeholder="请选择点云操作" size="small" >
                  <el-option value="startRecord" label="开始点云录制" />
                  <el-option value="pauseRecord" label="暂停点云录制" />
                  <el-option value="resumeRecord" label="继续点云录制" />
                  <el-option value="stopRecord" label="结束点云录制" />
              </el-select>
          </div>
      </div>
    </section>
  </div>
</template>

<style scoped>
.routeInfo { padding:12px 17px 18px; color:var(--command-text); font-size:13px; }
.setting { display:flex; justify-content:space-between; align-items:center; gap:10px; min-height:42px; }
.setting > :is(.el-select, .el-input) { width:58%; }
.range { padding:6px 0; }
.range .setting { min-height:30px; }
.range .el-input-number { width:132px; height:28px; }
.range :deep(.el-input__wrapper) { padding:0 26px; }
.range small { margin-left:3px; color:var(--command-muted); font-size:12px; }
.range :deep(.el-input__inner) { font:600 14px "Segoe UI",sans-serif; }
.range .el-slider { width:calc(100% - 12px); margin:2px 6px 0; }
details,h3 { margin:12px 0 0; border-top:1px solid var(--command-border); }
summary,h3 { padding:13px 0 8px; font-size:14px; font-weight:600; }
summary { cursor:pointer; }
.infoItem { padding:7px 0; }
.infoName { margin-bottom:6px; }
.infoItem :deep(.el-checkbox-group) { display:grid; grid-template-columns:1fr 1fr; gap:4px; }
.infoItem :deep(.el-checkbox) { margin:0; }
.infoItem :deep(.el-checkbox__label) { font-size:13px; }
.infoItem :deep(.el-radio-group) { gap:6px; }
.infoItem :deep(.el-radio) { margin:0; }
</style>
