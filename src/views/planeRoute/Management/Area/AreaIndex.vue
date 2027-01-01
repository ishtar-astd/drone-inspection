<script setup>
import { ref } from 'vue';
import mainBody from '../Area/AreaManage.vue'
import stream from '../../LiveStream/rtmp_flv.vue'
import uavInfo from './droneInfo.vue'
import imgList from './imgList.vue';
import dutyList from './dutyList.vue'
import { BorderBox8 } from "@kjgl77/datav-vue3";
import changeButton from '../../../../components/changeMainAndAssiant/changeButton.vue'
import useCzmAreaStore from "@/store/editOrOnduty/czmArea"
import latlon from '@/components/cesiumComponents/BigLatLonNoTimeline.vue'
import latlon124 from '@/components/cesiumComponents/ShowLatLonNoTimeline.vue'
const isMain = ref(true)
const isAssit = ref(true)

// 主副窗口切换
const StatusChange = () => {
  isAssit.value = !isAssit.value 
  isMain.value = !isMain.value
}
// 模块状态仓库获取
let areaStore = useCzmAreaStore()
</script>

<template>
<div v-if="areaStore.is_edit">
  <div class="layout route-workspace command-controls">
    <div class="newMinBody">
      <mainBody />
      <latlon></latlon>
    </div>
  </div>
</div>
<div v-else >
  <div class="layout route-workspace command-controls">
    <div class="dutyProcess">
      <dutyList></dutyList>
    </div>
    <div class="mainBody" v-if="isMain">
      <changeButton style="bottom: 70px; right: 25px;" @click="StatusChange"></changeButton>
      <mainBody />
      <latlon124></latlon124>
    </div>
    <div class="stream" v-if="!isAssit" >
      <changeButton @click="StatusChange"></changeButton>
      <mainBody />
    </div>
    <div class="droneinfo" >
      <uavInfo></uavInfo>
    </div>
    <div class="stream" v-if="isAssit" @click="StatusChange">
    <BorderBox8 style="position: absolute;background-color: var(--command-panel);overflow: hidden;text-align: left;width: 250px;height: 250px;resize: none;overflow: hidden;box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);text-align: center;border-radius: 8px;cursor: move;color: var(--command-text);z-index: 9;margin: 0px;margin-top: -1px;margin-left: -1px;padding: 3px;">
      <stream />
    </BorderBox8>
  </div>
  <div class="mainBody" v-if="!isMain" @click="StatusChange">
    <BorderBox8 style="position: absolute;background-color: var(--command-panel);overflow: hidden;text-align: left;width: 815px;resize: none;overflow: hidden;box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);text-align: center;border-radius: 8px;cursor: move;color: var(--command-text);z-index: 9;margin: 0px;margin-top: -1px;margin-left: -1px;padding: 3px;">
      <stream />
      <latlon124></latlon124>
    </BorderBox8>
  </div>
    <imgList></imgList>
  </div>
</div>
</template>
<style scoped>
.layout{
  padding:0px;
  margin:0px;
  width: 100%;
  height: 100%;
  overflow: hidden;
  background: rgba(255, 255, 255,0.05);
}
/* 任务进度 */
.dutyProcess{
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
.mainBody{
    position: absolute;
    width: 820px;
    /* dell 5520上显示63%合适 */
    min-height: 63%;
    height: 68%;
    top: 0%;
    right: 19.2%;
    background-color: color-mix(in srgb, var(--command-panel) 80%, transparent);
    overflow: hidden;
    border-radius: 5px;
    margin: 5px;
    /* padding: 5px; */
}
.newMinBody {
  position: absolute;
  inset: 0;
  overflow: hidden;
}
.newMinBody :deep(.latlng) {
  pointer-events:none;
  right: 14px;
  bottom: 28px;
  z-index: 5;
}
@media(max-width:1024px){
  .newMinBody :deep(.latlng){display:none}
}
/* cesium航区定位debug */
.cesiumDebug{
  width: 100%;
  height: 100%;
}
/* 无人机信息 */
.droneinfo{
    position: absolute;
    min-width: 250px;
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
.InfoTitle{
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
.info{
    position: relative;
    margin: 5px;
    padding: 5px;
    font-size: 15px;
    font-style: normal;
    text-align: left;
    color: var(--command-accent);
}
/* 无人机操作按钮组件 */
.autoControl{
  position: absolute;
  bottom: 0px;
  margin: 5px;
  padding: 5px;
}
.stream{
    position: absolute;
    min-width: 250px;
    width: 250px;
    min-height: 250px;
    height: 250px;
    top: 0px;
    left: 0px;
    background-color: color-mix(in srgb, var(--command-panel) 80%, transparent);
    overflow: hidden;
    margin: 5px;
    border-radius: 5px;
    padding: 1px;
}
/* 图片列表 */
.imgList{
    position: absolute;
    min-width: 825px;
    min-height: 200px;
    height: 228px;
    bottom: 0px;
    left: 260px;
    background-color: color-mix(in srgb, var(--command-panel) 80%, transparent);
    overflow: hidden;
    border-radius: 5px;
    margin: 5px;
    padding: 5px;
}
</style>