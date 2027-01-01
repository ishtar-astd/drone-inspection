<script setup>
import { ref, shallowRef } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { takeFlight } from '../inspectionFlight'
import sampleRoute from './MyPlane.json'
import InspectionViewer from '../BuildingInspectionDemo.vue'
import mainBody from '../FixedLine/index.vue'
import uavInfo from './droneInfo.vue'
import { BorderBox8 } from "@kjgl77/datav-vue3";
import useFixedLineStore from "@/store/editOrOnduty/fixedLine"
import latlon from '@/components/cesiumComponents/BigLatLon.vue'

const router = useRouter()
const route = useRoute()
const flight = takeFlight()
const simulation = !!flight || import.meta.env.MODE === 'inspection' || route.query.inspection === '1'
const demoFlight = flight || (simulation ? { points: sampleRoute, speed: 8 } : undefined)
const review = ref(false)
const telemetry = shallowRef()
function plan() {
  router.push({ name:'EditLine' })
}
// 模块状态仓库获取
let fixedLineStore = useFixedLineStore()
</script>
<template>
  <div v-if="simulation || fixedLineStore.is_edit" :class="{ 'native-inspection': simulation }">
    <div v-show="!review" class="simulation-map">
    <div class="layout route-workspace command-controls">
      <div class="newMinBody">
        <mainBody :inspection="demoFlight" @view="review=true" @position="telemetry=$event" @plan="plan"/>
      </div>
    </div>
    <latlon :simulation="simulation" :position="telemetry"/>
    </div>
    <InspectionViewer v-if="review" :position="telemetry" @back="review=false" @plan="plan"/>
  </div>
  <div v-else>
    <div class="layout route-workspace command-controls">
      <div class="mainBody">
        <mainBody />
        <latlon></latlon>
      </div>
      <div class="droneinfo">
        <uavInfo></uavInfo>
      </div>
    </div>
  </div>
</template>
<style scoped>
.simulation-map, .native-inspection { height:100%; width:100%; }
.layout {
  padding: 0px;
  margin: 0px;
  width: 100%;
  height: 100%;
  overflow: hidden;
  background: rgba(255, 255, 255, 0.05);
}

/* 任务进度 */
.dutyProcess {
  position: absolute;
  min-width: 250px;
  height: 65%;
  top: 33.5%;
  left: 0px;
  background-color: color-mix(in srgb, var(--command-panel) 80%, transparent);
  overflow: hidden;
  border-radius: 5px;
  margin: 5px;
  padding: 5px;
}

/* 主要容器 */
.mainBody {
  position: absolute;
  width: 80%;
  /* dell 5520上显示63%合适 */
  min-height: 63%;
  height: 98.5%;
  top: 0px;
  right: 270px;
  background-color: color-mix(in srgb, var(--command-panel) 80%, transparent);
  overflow: hidden;
  border-radius: 5px;
  margin: 5px;
  padding: 5px;
}
.newMinBody{
  position: absolute;
  width: 100%; 
  height: 99%;
  top: 0px;
  right: 0px; 
  background-color: color-mix(in srgb, var(--command-panel) 80%, transparent);
  overflow: hidden;
  border-radius: 5px;
  margin: 5px;
  padding: 5px;
}
/* 无人机信息 */
.droneinfo {
  position: absolute;
  min-width: 260px;
  min-height: 98.5%;
  top: 0px;
  right: 0px;
  background-color: color-mix(in srgb, var(--command-panel) 80%, transparent);
  overflow: hidden;
  border-radius: 5px;
  margin: 5px;
  padding: 5px;
}

/* 设备信息标题 */
.InfoTitle {
  position: relative;
  display: flex;
  justify-content: space-evenly;
  margin: 5px;
  padding: 5px;
  font-size: 20px;
  font-style: normal;
  text-align: left;
  color: var(--command-accent);
}

/* 无人机信息 */
.info {
  position: relative;
  margin: 5px;
  padding: 5px;
  font-size: 15px;
  font-style: normal;
  text-align: left;
  color: var(--command-accent);
}

/* 无人机操作按钮组件 */
.autoControl {
  position: absolute;
  bottom: 0px;
  margin: 5px;
  padding: 5px;
}

.stream {
  position: absolute;
  min-width: 250px;
  min-height: 250px;
  top: 0px;
  left: 0px;
  background-color: color-mix(in srgb, var(--command-panel) 80%, transparent);
  overflow: hidden;
  margin: 5px;
  border-radius: 5px;
  padding: 1px;
}

</style>
