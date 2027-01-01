<template>
  <div class="dashboard-container">
    <!-- 左侧卡片区域 -->
    <div class="left-cards">
      <!-- 无人机监控卡片 -->
      <div class="module-card">
        <div class="card-header">
          <h3 class="card-title">无人机监控</h3>
          <RouterLink class="inspection-link" to="/planeRoute/editLine">二维航线规划 ›</RouterLink>
        </div>
        <div class="card-body">
          <div class="card big-card">
            <div class="icon"><el-icon><Position/></el-icon></div>
            <div class="content">
              <p class="label">无人机在线总数量</p>
              <p class="value">{{ droneOnline }} 架</p>
            </div>
          </div>
          <div class="card small-card running">
            <div class="icon"><el-icon><Guide/></el-icon></div>
            <div class="content">
              <p class="label">执行中数量</p>
              <p class="value">{{ droneRunning }} 架</p>
            </div>
          </div>
          <div class="card small-card pending">
            <div class="icon"><el-icon><Timer/></el-icon></div>
            <div class="content">
              <p class="label">待执行数量</p>
              <p class="value">{{ dronePending }} 架</p>
            </div>
          </div>
        </div>
      </div>

      <!-- 机场监控卡片 -->
      <div class="module-card">
        <div class="card-header">
          <h3 class="card-title">设备调试</h3>
        </div>
        <div class="card-body">
          <Debugging />
        </div>
      </div>
    </div>

    <!-- 右侧卡片区域 -->
    <div class="right-cards">
      <!-- 机场设备卡片 -->
      <div class="module-card">
        <div class="card-header">
          <h3 class="card-title">机场设备</h3>
        </div>
        <div class="card-body dock-content">
          <div v-if="onlineDocks.data.length === 0" style="height: 150px; color: white; display: flex; align-items: center; justify-content: center;">
            <a-empty description="暂无设备接入" :image="noData" :image-style="{ height: '60px' }" />
          </div>
          <div v-else class="fz12" style="color: white;">
            <div v-for="dock in onlineDocks.data" :key="dock.sn" class="dock-item">
              <div class="dock-info-wrapper flex-row flex-justify-between flex-align-center">
                <div class="dock-main-info">
                  <div class="dock-title">
                    <a-tooltip :title="`${dock.gateway.callsign} - ${dock.callsign ?? 'No Drone'}`">
                      <div class="text-hidden">{{ dock.gateway.callsign }} - {{ dock.callsign ?? 'No Drone' }}</div>
                    </a-tooltip>
                  </div>

                  <div class="mt5 flex-align-center flex-row flex-justify-between" style="background: #595959;">
                    <div class="flex-align-center flex-row">
                      <span class="ml5 mr5"><RobotOutlined /></span>
                      <div class="font-bold text-hidden" :style="dockInfo[dock.gateway.sn] && dockInfo[dock.gateway.sn].basic_osd?.mode_code !== EDockModeCode.Disconnected ? 'color: #00ee8b; max-width: 80px;' :  'color: red; max-width: 80px;'">
                        {{ dockInfo[dock.gateway.sn] ? EDockModeCode[dockInfo[dock.gateway.sn].basic_osd?.mode_code] : EDockModeCode[EDockModeCode.Disconnected] }}
                      </div>
                    </div>
                  </div>
                  
                  <div class="mt5 flex-align-center flex-row flex-justify-between" style="background: #595959;">
                    <div class="flex-row">
                      <span class="ml5 mr5"><RocketOutlined /></span>
                      <div class="font-bold text-hidden" :style="deviceInfo[dock.sn] && deviceInfo[dock.sn].mode_code !== EModeCode.Disconnected ? 'color: #00ee8b; max-width: 80px;' :  'color: red; max-width: 80px;'">
                        {{ deviceInfo[dock.sn] ? EModeCode[deviceInfo[dock.sn].mode_code] : EModeCode[EModeCode.Disconnected] }}
                      </div>
                    </div>
                    <div class="mr5 flex-align-center flex-row" style="width: 85px; margin-right: 0; height: 18px;">
                      <div v-if="hmsInfo[dock.sn]" class="flex-align-center flex-row">
                        <div :class="hmsInfo[dock.sn][0].level === EHmsLevel.CAUTION ? 'caution-blink' :
                          hmsInfo[dock.sn][0].level === EHmsLevel.WARN ? 'warn-blink' : 'notice-blink'" style="width: 18px; height: 16px; text-align: center;">
                          <span :style="hmsInfo[dock.sn].length > 99 ? 'font-size: 11px' : 'font-size: 12px'">{{ hmsInfo[dock.sn].length }}</span>
                          <span class="fz10">{{ hmsInfo[dock.sn].length > 99 ? '+' : ''}}</span>
                        </div>
                        <!-- <a-popover trigger="click" placement="bottom" color="black" v-model:visible="hmsVisible[dock.sn]" @visibleChange="readHms(hmsVisible[dock.sn], dock.sn)"
                          :overlayStyle="{width: '200px', height: '300px'}">
                          <div :class="hmsInfo[dock.sn][0].level === EHmsLevel.CAUTION ? 'caution' :
                            hmsInfo[dock.sn][0].level === EHmsLevel.WARN ? 'warn' : 'notice'" style="margin-left: 3px; width: 62px; height: 16px;">
                              <span class="word-loop">{{ hmsInfo[dock.sn][0].message_en }}</span>
                          </div>
                          <template #content>
                              <a-collapse style="background: black; height: 300px; overflow-y: auto;" :bordered="false" expand-icon-position="right" :accordion="true">
                                  <a-collapse-panel v-for="hms in hmsInfo[dock.sn]" :key="hms.hms_id" :showArrow="false"
                                      style=" margin: 0 auto 3px auto; border: 0; width: 140px; border-radius: 3px"
                                      :class="hms.level === EHmsLevel.CAUTION ? 'caution' : hms.level === EHmsLevel.WARN ? 'warn' : 'notice'"
                                      >
                                      <template #header="{ isActive }">
                                          <div class="flex-row flex-align-center" style="width: 130px;">
                                              <div style="width: 110px;">
                                                  <span class="word-loop">{{ hms.message_en }}</span>
                                              </div>
                                              <div style="width: 20px; height: 15px; font-size: 10px; z-index: 2 " class="flex-row flex-align-center flex-justify-center"
                                                :class="hms.level === EHmsLevel.CAUTION ? 'caution' : hms.level === EHmsLevel.WARN ? 'warn' : 'notice'"
                                              >
                                                  <DoubleRightOutlined :rotate="isActive ? 90 : 0" />
                                              </div>
                                          </div>
                                      </template>

                                      <a-tooltip :title="hms.create_time">
                                          <div style="color: white;" class="text-hidden">{{ hms.create_time }}</div>
                                      </a-tooltip>
                                  </a-collapse-panel>
                              </a-collapse>
                          </template>
                        </a-popover> -->
                      </div>
                      <!-- <div v-else class="width-100" style="height: 90%; background: rgba(0, 0, 0, 0.35)"></div> -->
                    </div>
                  </div>
                </div>
                <div class="dock-action-btn flex-row flex-justify-center flex-align-center">
                  <div class="fz16" @click="switchVisible($event, dock, true, dockInfo[dock.gateway.sn] && dockInfo[dock.gateway.sn].basic_osd?.mode_code !== EDockModeCode.Disconnected)">
                      <a v-if="osdVisible.gateway_sn === dock.gateway.sn && osdVisible.visible"><EyeOutlined /></a>
                      <a v-else><EyeInvisibleOutlined /></a>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- 人员统计卡片 -->
      <div class="module-card">
        <div class="card-header">
          <h3 class="card-title">人员统计</h3>
        </div>
        <div class="card-body">
          <div class="stat-item">
            <div class="icon"><el-icon><User/></el-icon></div>
            <div class="text">
              <p>小区总人数</p>
              <p class="value">{{ pilotTotal }} 人</p>
            </div>
          </div>
          <div class="stat-item">
            <div class="icon"><el-icon><UserFilled/></el-icon></div>
            <div class="text">
              <p>在线管理人员数</p>
              <p class="value">{{ pilotOnline }} 人</p>
            </div>
          </div>
        </div>
      </div>

      <!-- 历史数据统计卡片 -->
      <div class="module-card">
        <div class="card-header">
          <h3 class="card-title">历史数据统计</h3>
        </div>
        <div class="card-body">
          <div class="history-stats">
            <div class="stat">
              <p>飞行总里程</p>
              <p class="value">{{ flightDistance }} km</p>
            </div>
            <div class="stat">
              <p>飞行总时长</p>
              <p class="value">{{ flightTime }} h</p>
            </div>
            <div class="stat">
              <p>飞行总架次</p>
              <p class="value">{{ flightCount }} 次</p>
            </div>
            <div class="stat">
              <p>航线总数量</p>
              <p class="value">{{ routeCount }} 条</p>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { Position, Guide, Timer, User, UserFilled } from '@element-plus/icons-vue'
import { computed, onMounted, reactive, ref, watch } from 'vue'
import { EDeviceTypeName, ELocalStorageKey, EHmsLevel } from '@/types'
import noData from '@/assets/icons/no-data.png'
import rc from '@/assets/icons/rc.png'
import { OnlineDevice, EModeCode, EDockModeCode } from '@/types/device'
import { useMyStore } from '@/store/index'
import { getDeviceTopo, getUnreadDeviceHms, updateDeviceHms } from '@/api/manage'
import Debugging from '@/views/home/component/remoteDebugging.vue'
// 导入需要的图标组件
import { 
  RobotOutlined, RocketOutlined, EyeOutlined, EyeInvisibleOutlined, 
  DoubleRightOutlined 
} from '@ant-design/icons-vue'
import { Empty, Tooltip, Popover, Collapse } from 'ant-design-vue'

const store = useMyStore()
const workspaceId = ref(localStorage.getItem(ELocalStorageKey.WorkspaceId)!)
const osdVisible = computed(() => store.state.osdVisible)
const hmsVisible = new Map<string, boolean>()
const scorllHeight = ref()

// 基础统计数据
const droneOnline = ref(0);
const droneRunning = ref(0);
const dronePending = ref(0);

const airportOnline = ref(33);
const airportRunning = ref(2);
const airportPending = ref(25);

const pilotTotal = ref(1853);
const pilotOnline = ref(1);

const flightDistance = ref('4367');
const flightTime = ref('434');
const flightCount = ref('5378');
const routeCount = ref('534');

// 设备数据
const onlineDevices = reactive({
  data: [] as OnlineDevice[]
})

const onlineDocks = reactive({
  data: [] as OnlineDevice[]
})

const deviceInfo = computed(() => store.state.deviceState.deviceInfo)
const dockInfo = computed(() => store.state.deviceState.dockInfo)
const hmsInfo = computed({
  get: () => store.state.hmsInfo,
  set: (val) => {
    return val
  }
})

// 方法
const showStatus = (index: number) => {
  alert(`设备 ${index + 1} 的状态信息`);
};
// 获取在线参数
const getOnlineTopo = () => {
  getDeviceTopo(workspaceId.value).then((res) => {
    if (res.code !== 0) {
      return
    }
    onlineDevices.data = []
    onlineDocks.data = []
    res.data.forEach((gateway: any) => {
      const child = gateway.children
      const device: OnlineDevice = {
        model: child?.device_name,
        callsign: child?.nickname,
        sn: child?.device_sn,
        mode: EModeCode.Disconnected,
        gateway: {
          model: gateway?.device_name,
          callsign: gateway?.nickname,
          sn: gateway?.device_sn,
          domain: gateway?.domain
        },
        payload: []
      }
      child?.payloads_list.forEach((payload: any) => {
        device.payload.push({
          index: payload.index,
          model: payload.model,
          payload_name: payload.payload_name,
          payload_sn: payload.payload_sn,
          control_source: payload.control_source,
          payload_index: payload.payload_index
        })
      })
      if (EDeviceTypeName.Dock === gateway.domain) {
        hmsVisible.set(device.sn, false)
        hmsVisible.set(device.gateway.sn, false)
        onlineDocks.data.push(device)
      }
      if (gateway.status && EDeviceTypeName.Gateway === gateway.domain) {
        onlineDevices.data.push(device)
      }
    })
  })
}

const switchVisible = (e: any, device: OnlineDevice, isDock: boolean, isClick: boolean) => {
  if (!isClick) {
    e.target.style.cursor = 'not-allowed'
    return
  }
  if (device.sn === osdVisible.value.sn) {
    osdVisible.value.visible = !osdVisible.value.visible
  } else {
    osdVisible.value.sn = device.sn
    osdVisible.value.callsign = device.callsign
    osdVisible.value.model = device.model
    osdVisible.value.visible = true
    osdVisible.value.gateway_sn = device.gateway.sn
    osdVisible.value.is_dock = isDock
    osdVisible.value.gateway_callsign = device.gateway.callsign
    osdVisible.value.payloads = device.payload
  }
  store.commit('SET_OSD_VISIBLE_INFO', osdVisible)
}

const getUnreadHms = (sn: string) => {
  getUnreadDeviceHms(workspaceId.value, sn).then(res => {
    if (res.data.length !== 0) {
      hmsInfo.value[sn] = res.data
    }
  })
}
// 获取在线设备的Hms
const getOnlineDeviceHms = () => {
  // dock
  const snList = Object.keys(dockInfo.value)
  if (snList.length === 0) {
    return
  }
  snList.forEach(sn => {
    getUnreadHms(sn)
  })
  // drone
  const deviceSnList = Object.keys(deviceInfo.value)
  if (deviceSnList.length === 0) {
    return
  }
  deviceSnList.forEach(sn => {
    getUnreadHms(sn)
  })
}
// 读取Hms，设备问题云端显示
const readHms = (visiable: boolean, sn: string) => {
  if (!visiable) {
    updateDeviceHms(workspaceId.value, sn).then(res => {
      if (res.code === 0) {
        delete hmsInfo.value[sn]
      }
    })
  }
}
// 开启其他直播流
const openLivestreamOthers = () => {
  store.commit('SET_LIVESTREAM_OTHERS_VISIBLE', true)
}
// 开启声网直播流
const openLivestreamAgora = () => {
  store.commit('SET_LIVESTREAM_AGORA_VISIBLE', true)
}

// 生命周期
onMounted(() => {
  getOnlineTopo()
  setTimeout(() => {
    watch(() => store.state.deviceStatusEvent,
      data => {
        getOnlineTopo()
        if (data.deviceOnline.sn) {
          getUnreadHms(data.deviceOnline.sn)
        }
      },
      {
        deep: true
      }
    )
    getOnlineDeviceHms()
  }, 3000)
  
  const element = document.getElementsByClassName('scrollbar').item(0) as HTMLDivElement
  const parent = element?.parentNode as HTMLDivElement
  scorllHeight.value = parent?.clientHeight - parent?.firstElementChild?.clientHeight
})
</script>

<style scoped>
.inspection-link {
  margin-left: auto;
  color: var(--command-accent);
  font-size: 13px;
}
.inspection-link:hover { text-decoration: underline; }

.dashboard-container {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  padding: 20px;
  display: flex;
  justify-content: space-between;
  z-index: 10;
  pointer-events: none; /* 允许鼠标事件穿透到地图 */
}

.dashboard-container > div {
  pointer-events: auto; /* 恢复卡片的鼠标事件 */
}

/* 左侧卡片容器 */
.left-cards {
  display: flex;
  flex-direction: column;
  gap: 20px;
  width: 280px;
}

/* 右侧卡片容器 */
.right-cards {
  display: flex;
  flex-direction: column;
  gap: 20px;
  width: 300px;
}

/* 通用模块卡片样式 */
.module-card {
  margin-top: 10%;
  background: color-mix(in srgb, var(--command-panel) 60%, transparent);
  backdrop-filter: blur(10px);
  border-radius: 12px;
  box-shadow: 0 4px 15px rgba(0, 0, 0, 0.3);
  border: 1px solid color-mix(in srgb, var(--command-accent) 20%, transparent);
  overflow: hidden;
  transition: all 0.3s ease;
}

.module-card:hover {
  box-shadow: 0 6px 20px color-mix(in srgb, var(--command-accent) 40%, transparent);
  border-color: color-mix(in srgb, var(--command-accent) 40%, transparent);
}

/* 卡片头部 */
.card-header {
  padding: 12px 20px;
  background: color-mix(in srgb, var(--command-accent) 10%, transparent);
  border-bottom: 1px solid color-mix(in srgb, var(--command-accent) 20%, transparent);
}

.card-title {
  color: var(--command-accent);
  font-size: 16px;
  font-weight: 600;
  margin: 0;
  display: flex;
  align-items: center;
}

.card-title::before {
  content: '';
  display: inline-block;
  width: 4px;
  height: 16px;
  background: var(--command-accent);
  margin-right: 8px;
  border-radius: 2px;
}

/* 卡片内容区 */
.card-body {
  padding: 15px;
}

/* 无人机/机场监控卡片内部样式 */
.card {
  background: color-mix(in srgb, var(--command-raised) 60%, transparent);
  border: 1px solid color-mix(in srgb, var(--command-accent) 30%, transparent);
  border-radius: 8px;
  padding: 12px;
  margin-bottom: 10px;
  display: flex;
  align-items: center;
  transition: all 0.3s;
}

.card:hover {
  box-shadow: 0 0 10px color-mix(in srgb, var(--command-accent) 40%, transparent);
  transform: translateY(-2px);
}

.big-card {
  flex-direction: column;
  gap: 8px;
  text-align: center;
}

.small-card {
  justify-content: space-between;
  padding: 10px;
  font-size: 14px;
}

.small-card.running {
  background: color-mix(in srgb, var(--command-accent) 20%, transparent);
  border: 1px solid var(--command-accent);
}

.small-card.pending {
  background: rgba(255, 204, 0, 0.2);
  border: 1px solid #ffcc00;
}

.icon {
  font-size: 20px;
  color: var(--command-accent);
  margin-right: 10px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.content {
  flex: 1;
}

.label {
  font-size: 12px;
  opacity: 0.8;
  margin: 0 0 4px 0;
  color: #e0e0e0;
}

.value {
  font-size: 18px;
  font-weight: bold;
  margin: 0;
  color: #ffffff;
}

/* 人员统计样式 */
.stat-item {
  display: flex;
  align-items: center;
  margin-bottom: 12px;
  padding: 10px;
  background: color-mix(in srgb, var(--command-raised) 50%, transparent);
  border-radius: 6px;
  transition: all 0.3s;
}

.stat-item:last-child {
  margin-bottom: 0;
}

.stat-item:hover {
  background: color-mix(in srgb, var(--command-raised) 70%, transparent);
}

.stat-item .icon {
  font-size: 24px;
  color: var(--command-accent);
  margin-right: 10px;
}

.stat-item .text {
  flex: 1;
}

.stat-item .text p {
  margin: 0 0 4px 0;
  font-size: 12px;
  color: #e0e0e0;
}

.stat-item .value {
  font-size: 16px;
}

/* 历史数据统计样式 */
.history-stats {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 10px;
  margin-top: 5px;
}

.history-stats .stat {
  text-align: center;
  padding: 12px 8px;
  background: color-mix(in srgb, var(--command-raised) 50%, transparent);
  border-radius: 6px;
  transition: all 0.3s;
}

.history-stats .stat:hover {
  background: color-mix(in srgb, var(--command-raised) 70%, transparent);
  transform: translateY(-2px);
}

.history-stats .stat p {
  margin: 0 0 4px 0;
  font-size: 12px;
  color: #e0e0e0;
}

.history-stats .value {
  font-size: 14px;
  font-weight: bold;
}

/* 机场设备样式 */
.dock-content {
  max-height: 400px;
  overflow-y: auto;
  padding-right: 5px;
}

.dock-content::-webkit-scrollbar {
  width: 4px;
}

.dock-content::-webkit-scrollbar-track {
  background: rgba(0, 0, 0, 0.2);
  border-radius: 2px;
}

.dock-content::-webkit-scrollbar-thumb {
  background: var(--command-accent);
  border-radius: 2px;
}

.dock-item {
  background: #3c3c3c;
  height: 90px;
  width: 100%;
  margin-bottom: 10px;
  border-radius: 4px;
  overflow: hidden;
}

.dock-info-wrapper {
  height: 100%;
  width: 100%;
}

.dock-main-info {
  padding: 0px 5px 8px 8px;
  width: 88%;
}

.dock-title {
  color: #ffffff;
  width: 80%;
  height: 30px;
  line-height: 30px;
  font-size: 16px;
}

.dock-title .text-hidden {
  max-width: 200px;
}

.dock-action-btn {
  background: #595959;
  height: 100%;
  width: 40px;
  cursor: pointer;
}

/* HMS相关样式 */
.text-hidden {
  overflow: hidden !important;
  text-overflow: ellipsis !important;
  white-space: nowrap;
  -o-text-overflow: ellipsis;
}

.font-bold {
  font-weight: 700;
}

.mt5 {
  margin-top: 5px;
}

.ml5 {
  margin-left: 5px;
}

.mr5 {
  margin-right: 5px;
}

.fz10 {
  font-size: 10px;
}

.fz12 {
  font-size: 12px;
}

.fz16 {
  font-size: 16px;
  color: #ffffff;
}

.width-100 {
  width: 100%;
}

.flex-row {
  display: flex;
  flex-direction: row;
}

.flex-align-center {
  align-items: center;
}

.flex-justify-between {
  justify-content: space-between;
}

.flex-justify-center {
  justify-content: center;
}

/* HMS状态样式 */
.notice-blink {
  background: #52c41a;
  animation: blink 500ms infinite;
}

.caution-blink {
  background: #fa8c16;
  animation: blink 500ms infinite;
}

.warn-blink {
  background: #f5222d;
  animation: blink 500ms infinite;
}

.notice {
  background: #52c41a;
  overflow: hidden;
  cursor: pointer;
}

.caution {
  background: #fa8c16;
  cursor: pointer;
  overflow: hidden;
}

.warn {
  background: #f5222d;
  cursor: pointer;
  overflow: hidden;
}

.word-loop {
  white-space: nowrap;
  display: inline-block;
  animation: 10s loop linear infinite normal;
}

@keyframes blink {
  from {
    opacity: 1;
  }
  50% {
    opacity: 0.35;
  }
  to {
    opacity: 1;
  }
}

@keyframes loop {
  0% {
    transform: translateX(20px);
    -webkit-transform: translateX(20px);
  }
  100% {
    transform: translateX(-100%);
    -webkit-transform: translateX(-100%);
  }
}

/* Home dashboard visual refresh */
.dashboard-container {
  position: absolute;
  inset: 0;
  width: 100%;
  height: 100%;
  padding: 22px 20px 22px 12px;
  overflow: hidden;
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 16px;
  z-index: 10;
  pointer-events: none;
}

.dashboard-container > div {
  pointer-events: auto;
}

.left-cards,
.right-cards {
  display: flex;
  flex-direction: column;
  gap: 14px;
  max-height: 100%;
  padding-right: 3px;
  overflow-y: auto;
  scrollbar-width: thin;
  scrollbar-color: color-mix(in srgb, var(--command-accent) 48%, transparent) transparent;
}

.left-cards {
  width: 286px;
}

.right-cards {
  width: 310px;
}

.left-cards::-webkit-scrollbar,
.right-cards::-webkit-scrollbar,
.dock-content::-webkit-scrollbar {
  width: 4px;
}

.left-cards::-webkit-scrollbar-thumb,
.right-cards::-webkit-scrollbar-thumb,
.dock-content::-webkit-scrollbar-thumb {
  border-radius: 4px;
  background: color-mix(in srgb, var(--command-accent) 48%, transparent);
}

.left-cards::-webkit-scrollbar-track,
.right-cards::-webkit-scrollbar-track,
.dock-content::-webkit-scrollbar-track {
  background: transparent;
}

.module-card {
  flex: 0 0 auto;
  margin-top: 0;
  overflow: hidden;
  border: 1px solid color-mix(in srgb, var(--command-accent) 18%, transparent);
  border-radius: 8px;
  background:
    linear-gradient(150deg, color-mix(in srgb, var(--command-panel) 91%, transparent) 0%, color-mix(in srgb, var(--command-background) 86%, transparent) 100%);
  box-shadow: 0 14px 32px color-mix(in srgb, var(--command-background) 22%, transparent);
  backdrop-filter: blur(14px);
  transition: border-color 160ms ease, background 160ms ease;
}

.module-card:hover {
  border-color: color-mix(in srgb, var(--command-accent) 28%, transparent);
  box-shadow: 0 14px 32px color-mix(in srgb, var(--command-background) 22%, transparent);
}

.card-header {
  min-height: 43px;
  padding: 0 14px;
  display: flex;
  align-items: center;
  border-bottom: 1px solid color-mix(in srgb, var(--command-accent) 12%, transparent);
  background: color-mix(in srgb, var(--command-panel) 20%, transparent);
}

.card-title {
  gap: 8px;
  margin: 0;
  color: var(--command-text);
  font-size: 15px;
  font-weight: 600;
  line-height: 1.4;
}

.card-title::before {
  width: 3px;
  height: 15px;
  margin-right: 0;
  border-radius: 2px;
  background: var(--command-accent);
  box-shadow: none;
}

.card-body {
  padding: 13px;
}

.card {
  margin-bottom: 9px;
  padding: 11px 12px;
  border: 1px solid color-mix(in srgb, var(--command-accent) 13%, transparent);
  border-radius: 6px;
  background: color-mix(in srgb, var(--command-panel) 56%, transparent);
  transition: border-color 160ms ease, background 160ms ease;
}

.card:last-child {
  margin-bottom: 0;
}

.card:hover {
  border-color: color-mix(in srgb, var(--command-accent) 24%, transparent);
  background: color-mix(in srgb, var(--command-raised) 64%, transparent);
  box-shadow: none;
  transform: none;
}

.big-card {
  flex-direction: row;
  gap: 12px;
  text-align: left;
  background:
    linear-gradient(100deg, color-mix(in srgb, var(--command-accent-soft) 42%, transparent) 0%, color-mix(in srgb, var(--command-raised) 58%, transparent) 100%);
}

.small-card {
  justify-content: space-between;
  padding: 10px 12px;
  font-size: 13px;
}

.small-card.running {
  border-color: rgba(45, 212, 191, 0.22);
  background: rgba(17, 94, 89, 0.18);
}

.small-card.pending {
  border-color: rgba(245, 185, 77, 0.2);
  background: rgba(120, 82, 22, 0.16);
}

.icon {
  flex: 0 0 auto;
  width: 30px;
  height: 30px;
  margin-right: 10px;
  border: 1px solid color-mix(in srgb, var(--command-accent) 18%, transparent);
  border-radius: 6px;
  background: color-mix(in srgb, var(--command-accent) 10%, transparent);
  color: var(--command-accent);
  font-size: 17px;
}

.big-card .icon {
  width: 36px;
  height: 36px;
  margin-right: 0;
  font-size: 19px;
}

.small-card .icon {
  margin-right: 9px;
}

.content {
  min-width: 0;
}

.big-card .content {
  display: flex;
  flex: 1;
  flex-direction: column;
  justify-content: center;
}

.label {
  margin: 0 0 4px;
  overflow: hidden;
  color: var(--command-muted);
  font-size: 12px;
  line-height: 1.4;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.value {
  margin: 0;
  color: var(--command-text);
  font-size: 18px;
  font-weight: 650;
  line-height: 1.25;
}

.big-card .value {
  font-size: 23px;
}

.stat-item {
  margin-bottom: 9px;
  padding: 10px 11px;
  border: 1px solid color-mix(in srgb, var(--command-accent) 11%, transparent);
  border-radius: 6px;
  background: color-mix(in srgb, var(--command-panel) 48%, transparent);
  transition: border-color 160ms ease, background 160ms ease;
}

.stat-item:hover {
  border-color: color-mix(in srgb, var(--command-accent) 20%, transparent);
  background: color-mix(in srgb, var(--command-raised) 58%, transparent);
}

.stat-item .icon {
  width: 32px;
  height: 32px;
  margin-right: 10px;
  font-size: 19px;
}

.stat-item .text p {
  margin: 0 0 4px;
  color: var(--command-muted);
  font-size: 12px;
  line-height: 1.4;
}

.stat-item .value {
  font-size: 17px;
  font-weight: 650;
}

.history-stats {
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 9px;
  margin-top: 0;
}

.history-stats .stat {
  padding: 11px 9px;
  border: 1px solid color-mix(in srgb, var(--command-accent) 10%, transparent);
  border-radius: 6px;
  background: color-mix(in srgb, var(--command-panel) 46%, transparent);
  transition: border-color 160ms ease, background 160ms ease;
}

.history-stats .stat:hover {
  border-color: color-mix(in srgb, var(--command-accent) 20%, transparent);
  background: color-mix(in srgb, var(--command-raised) 58%, transparent);
  transform: none;
}

.history-stats .stat p {
  margin: 0 0 5px;
  color: var(--command-muted);
  font-size: 11px;
  line-height: 1.4;
}

.history-stats .value {
  color: var(--command-text);
  font-size: 15px;
  font-weight: 650;
}

.dock-content {
  max-height: 250px;
  padding: 12px;
  overflow-y: auto;
}

.dock-item {
  height: 86px;
  margin-bottom: 9px;
  overflow: hidden;
  border: 1px solid color-mix(in srgb, var(--command-accent) 12%, transparent);
  border-radius: 6px;
  background: color-mix(in srgb, var(--command-panel) 76%, transparent);
}

.dock-item:last-child {
  margin-bottom: 0;
}

.dock-main-info {
  width: 88%;
  padding: 8px 8px 7px 10px;
}

.dock-main-info > .mt5 {
  min-height: 22px;
  padding: 2px 6px;
  border: 1px solid color-mix(in srgb, var(--command-accent) 10%, transparent);
  border-radius: 4px;
  background: color-mix(in srgb, var(--command-panel) 72%, transparent) !important;
}

.dock-title {
  width: 100%;
  height: 27px;
  color: var(--command-text);
  font-size: 14px;
  font-weight: 600;
  line-height: 27px;
}

.dock-title .text-hidden {
  max-width: 100%;
}

.dock-action-btn {
  width: 38px;
  height: 100%;
  background: color-mix(in srgb, var(--command-raised) 72%, transparent);
  color: var(--command-muted);
}

.dock-content :deep(.ant-empty) {
  color: var(--command-muted);
}

.dock-content :deep(.ant-empty-img-simple) {
  filter: saturate(0.35) brightness(0.9);
}

.font-bold {
  font-weight: 600;
  text-shadow: none;
}

.fz16 {
  color: var(--command-muted);
}

:deep(.debugging-container) {
  max-height: 286px;
  padding: 0;
}

:deep(.button-grid) {
  gap: 7px;
}

:deep(.debug-button) {
  min-height: 34px;
  padding: 7px 9px;
  overflow: hidden;
  border: 1px solid color-mix(in srgb, var(--command-accent) 16%, transparent) !important;
  border-radius: 5px;
  background: color-mix(in srgb, var(--command-raised) 76%, transparent) !important;
  color: var(--command-muted) !important;
  font-size: 12px;
  font-weight: 500;
  line-height: 1.25;
  text-overflow: ellipsis;
  white-space: nowrap;
  box-shadow: none;
  transition: border-color 160ms ease, background 160ms ease, color 160ms ease;
}

:deep(.debug-button:hover) {
  border-color: color-mix(in srgb, var(--command-accent) 34%, transparent) !important;
  background: color-mix(in srgb, var(--command-raised) 86%, transparent) !important;
  color: var(--command-text) !important;
}

:deep(.debug-button:active) {
  background: color-mix(in srgb, var(--command-accent-soft) 90%, transparent) !important;
}

:deep(.debug-button:focus-visible) {
  outline: 2px solid var(--command-accent);
  outline-offset: 2px;
}

:deep(.debug-button:disabled) {
  border-color: color-mix(in srgb, var(--command-muted) 12%, transparent) !important;
  background: color-mix(in srgb, var(--command-muted) 18%, transparent) !important;
  color: color-mix(in srgb, var(--command-text) 38%, transparent) !important;
  cursor: not-allowed;
}

.notice-blink,
.caution-blink,
.warn-blink {
  border-radius: 3px;
  color: #ffffff;
  font-weight: 600;
}

.notice {
  background: #2f9d68;
}

.caution {
  background: #c47b20;
}

.warn {
  background: #ca4545;
}

@media (max-width: 1200px) {
  .dashboard-container {
    padding-right: 14px;
  }

  .left-cards {
    width: 268px;
  }

  .right-cards {
    width: 288px;
  }
}

@media (max-width: 768px) {
  .dashboard-container {
    top: auto;
    right: 0;
    bottom: 0;
    left: 0;
    width: 100%;
    height: 58%;
    padding: 42px 12px 18px;
    overflow-x: hidden;
    overflow-y: auto;
    display: flex;
    flex-direction: column;
    align-items: stretch;
    justify-content: flex-start;
    gap: 12px;
    background:
      linear-gradient(180deg,transparent,var(--command-panel-glass) 10%,var(--command-background));
    pointer-events: auto;
    scrollbar-width: thin;
    scrollbar-color: color-mix(in srgb, var(--command-accent) 48%, transparent) transparent;
  }

  .dashboard-container::-webkit-scrollbar {
    width: 4px;
  }

  .dashboard-container::-webkit-scrollbar-thumb {
    border-radius: 4px;
    background: color-mix(in srgb, var(--command-accent) 48%, transparent);
  }

  .left-cards,
  .right-cards {
    width: 100%;
    max-height: none;
    padding-right: 0;
    overflow: visible;
    gap: 12px;
  }

  .module-card {
    background: color-mix(in srgb, var(--command-panel) 97%, transparent);
    backdrop-filter: none;
  }

  .card-header {
    min-height: 42px;
  }

  .big-card {
    flex-direction: row;
  }

  .dock-content {
    max-height: none;
  }

  :deep(.debugging-container) {
    max-height: none;
  }
}

@media (max-width: 420px) {
  .dashboard-container {
    height: 60%;
    padding-left: 10px;
    padding-right: 10px;
  }

  .right-cards {
    width: 100%;
  }

  :deep(.button-grid) {
    gap: 6px;
  }

  :deep(.debug-button) {
    min-height: 36px;
    padding: 6px 7px;
    font-size: 11px;
  }
}

@media (max-height: 760px) and (min-width: 769px) {
  .dashboard-container {
    padding-top: 14px;
    padding-bottom: 14px;
  }

  .card-body {
    padding: 10px;
  }

  .dock-content {
    max-height: 190px;
  }

  :deep(.debugging-container) {
    max-height: 220px;
  }
}
</style>
