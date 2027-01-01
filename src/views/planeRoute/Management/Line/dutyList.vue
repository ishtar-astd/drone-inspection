<script setup>
import { BorderBox10 } from '@kjgl77/datav-vue3';
import useLineStore from '@/store/editOrOnduty/line';
import { convertSecondsToTime } from '@/utils/times/secondTotime'
import { TimestampToDate } from '@/utils/times/timestampToDate'
import SideDrawer from '@/views/planeRoute/LiveStream/sidedrawerDock.vue';
import { ref } from 'vue';
const lineStore = useLineStore();
const times = convertSecondsToTime(lineStore.lineLength/lineStore.velocity)
const dutyDuringTime = lineStore.lineLength/lineStore.velocity * 1000
const startTime = new Date().getTime()
const sideDrawer = ref();
const openSideDrawer = () => {
    sideDrawer.value.openDrawer();
}
</script>
<template>
<!-- <div class="LineDutyList"> -->
<BorderBox10 style="position: absolute;min-width: 250px;min-height: 355px;width: 250px;top: 0px;left: 0px;background-color: rgba(49, 68, 83,0.8);overflow: hidden;z-index: 9;">
	<div class="dutyTitle">航线任务栏</div>
    <el-progress type="dashboard" :percentage="80" style="margin: 5px;margin-left: 25%;">
      <template #default="{ percentage }">
        <span class="percentage-value">{{ percentage }}%</span>
        <span class="percentage-label">Progressing</span>
      </template>
    </el-progress>
    <div class="sumInfo">
        <div>航线全长: {{ lineStore.lineLength.toFixed(3) }} m</div>
        <div>航点: {{ lineStore.pointList.length }} 个</div>
        <div>预计用时: {{ times[0].toFixed(0) }}时{{ times[1].toFixed(0) }}分{{ times[2].toFixed(3) }}秒</div>
    </div>
    <div class="dutyList">
        <div class="duty">
            {{ TimestampToDate(startTime + dutyDuringTime * 0.05) }} 到达指定位置
        </div> 
        <div class="duty"> 
            {{ TimestampToDate(startTime + dutyDuringTime * 0.10) }} 自检完成
        </div> 
        <div class="duty"> 
            {{ TimestampToDate(startTime + dutyDuringTime * 0.80) }} 航线完成
        </div> 
        <div class="duty"> 
            {{ TimestampToDate(startTime + dutyDuringTime ) }} 返回起点
        </div> 
    </div>
    <div class="side-drawer-container" v-if="!lineStore.is_edit">
        <SideDrawer ref="sideDrawer" />
        <img @click="openSideDrawer"  src="@/assets/icons/sideDrawer2.svg"  alt="侧拉栏图标"  class="toggle-icon" style="position: relative;z-index: 1005;cursor: pointer;border: none;left: 20px;top:-5px"/>
    </div>
</BorderBox10>
<!-- </div> -->
</template>
<style scoped>
.LineDutyList{
    position: absolute;
    min-width: 250px;
    /* height: 80%; */
    min-height: 355px;
    top: 0px;
    left: 0px;
    background-color: rgba(49, 68, 83,0.8);
    overflow: hidden;
    z-index: 9;
}
.dutyTitle{
    margin-top: 15px;
	font-size: 20px;
	font-style: normal;
    text-align: center;
	/* 字体颜色 */
    color: #ffffff;
}
.dutyList{
    margin: 10px;
}
.sumInfo{
    font-size: 15px;
    color: #ffffff;
    margin-left: 16%;
}
.duty{
    font-size: 12px;
    font-style: normal;
    font-weight: bold;
    text-align: left;
    background-color: rgba(00, 00, 00, 0.5);
    padding: 5px;
    margin: 2px;
    border-radius: 2px;
    color: white;
}
.percentage-value {
  display: block;
  margin-top: 5px;
  color: white;
  font-size: 14px;
}
.percentage-label {
  display: block;
  margin-top: 10px;
  font-size: 6px;
}
.demo-progress .el-progress--line {
  margin-bottom: 5px;
  max-width: 60px;
}
.demo-progress .el-progress--circle {
  margin-right: 5px;
}
</style>