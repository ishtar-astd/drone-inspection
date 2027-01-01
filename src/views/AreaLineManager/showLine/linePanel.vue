<script setup lang="ts">
import { reactive, ref,watch,defineEmits, onMounted,onUnmounted} from 'vue'
import { BorderBox8 } from '@kjgl77/datav-vue3';
import useKmlPointListStore from '@/store/pointFromKml/kmlPointList'
import useActionPanelStore from '@/store/pointFromKml/panel/actionPanel'
import { ElMessage } from 'element-plus';
import * as turf from '@turf/turf'
import { convertSecondsToTime } from '@/utils/times/secondTotime'
const kmlPointStore = useKmlPointListStore()
const actionPanelStore = useActionPanelStore()

const selectedIndex = ref(-1)
// 从localStorage中获取航点数据
let coordinateString = localStorage.getItem('pointFromKmlList')
// 将字符串分割成一维数组
const coordinatesArray = coordinateString.split(',');
// 将一维数组转换为二维数组，每两个元素组成一个子数组
const changePoints = ref([]);
for (let i = 0; i < coordinatesArray.length; i += 2) {
  if (i + 1 < coordinatesArray.length) {
    changePoints.value.push([parseFloat(coordinatesArray[i]), parseFloat(coordinatesArray[i + 1])]);
  }
}
var points = ref([])
if(kmlPointStore.pointFromKmlList.length) {
    points.value = kmlPointStore.pointFromKmlList
}
else {
  points.value = changePoints.value
}

console.log('points', points.value);
// mock的航高数据和目标点数据
const altitude = ref(100);
const coordinates = ref('0.000000, 0.000000');
// 初始化航点数据,无过多实际意义
if(kmlPointStore.pointFromKmlList.length) {
  coordinates.value = `${points.value[0][0]},${points.value[0][1]}`;
}else if(changePoints.value.length) {
  coordinates.value = `${changePoints.value[0][0]},${changePoints.value[0][1]}`;
}
// mock数据
let info = ref({
        pointsCount: 0,
        flyLength: 0,
        flyTime:[0,0,0]
})

// total
if(points.value.length) {
    var toatlPoint = turf.lineString(points.value)
    var totalLength = turf.length(toatlPoint, { units: 'miles' })
    info.value.pointsCount = points.value.length
    info.value.flyLength = totalLength
    let times = totalLength *1000 / 5 
    info.value.flyTime = convertSecondsToTime(times)
}

// 航点动作设置
const handleActionSelection = (index:number) => {
    actionPanelStore.isSetting = true
};

function moveRight() {
  if(selectedIndex.value === -1) {
    ElMessage.warning('请先选择一个航点')
    return
  }
  const [lat, lng] = coordinates.value.split(',').map(Number);
  kmlPointStore.pointFromKmlList[selectedIndex.value] = [lat + 0.00001, lng]
  kmlPointStore.RestorePointList()
  coordinates.value = `${(lat + 0.00001).toFixed(5)},${lng.toFixed(5)}`;
  ElMessage.success('向西移动0.00001°');
}

function moveUp() {
  if(selectedIndex.value === -1) {
    ElMessage.warning('请先选择一个航点')
    return
  }
  const [lat, lng] = coordinates.value.split(',').map(Number);
  kmlPointStore.pointFromKmlList[selectedIndex.value] = [lat, lng + 0.00001]
  kmlPointStore.RestorePointList()
  coordinates.value = `${lat.toFixed(5)},${(lng + 0.00001).toFixed(5)}`; 
  ElMessage.success('向北移动0.00001°');
}

function moveLeft() {
  if(selectedIndex.value === -1) {
    ElMessage.warning('请先选择一个航点')
    return
  }
  const [lat, lng] = coordinates.value.split(',').map(Number);
  kmlPointStore.pointFromKmlList[selectedIndex.value] = [lat - 0.00001, lng]
  kmlPointStore.RestorePointList()
  coordinates.value = `${(lat - 0.00001).toFixed(5)},${lng.toFixed(5)}`; 
  ElMessage.success('向东移动0.00001°');
}

function moveDown() {
  if(selectedIndex.value === -1) {
    ElMessage.warning('请先选择一个航点')
    return
  }
  const [lat, lng] = coordinates.value.split(',').map(Number);
  kmlPointStore.pointFromKmlList[selectedIndex.value] = [lat, lng - 0.00001]
  kmlPointStore.RestorePointList()
  coordinates.value = `${lat.toFixed(5)},${(lng - 0.00001).toFixed(5)}`; 
  ElMessage.success('向南移动0.00001°');
}
// defineEmits是一个用于定义组件可以触发的自定义事件的函数
const emits = defineEmits(['sendKey', 'sendCameraKey']);
const handleKeyPress = (event) => {
  switch (event.key) {
    case 'W':
    case 'w':
      moveUp()
      emits('sendKey', 'w');
      break;
    case 'A':
    case 'a':
      moveLeft()
      emits('sendKey', 'a');
      break;
    case 'S':
    case 's':
      moveDown()
      emits('sendKey', 's');
      break;
    case 'D':
    case 'd':
      moveRight()
      emits('sendKey', 'd');
      break;
//     case 'E':
//     case 'e':
//       ElMessage.success('右转10°');
//       emits('sendKey', 'e');
//     break;
//     case 'Q':
//     case 'q':
//       ElMessage.success('左转10°');
//       emits('sendKey', 'q');
//     break;
//     case 'Z':
//     case 'z':
//       ElMessage.success('一键起飞成功');
//       emits('sendKey', 'z');
//       break;
//     case 'B':
//     case 'b':
//       ElMessage.success('原地降落成功，可选择是否返航或悬停');
//       emits('sendKey', 'b');
//       break;
//     // 添加对方向键的监听
//     case 'ArrowUp':
//       ElMessage.success('相机上3弧度');
//       emits('sendCameraKey', 'ArrowUp');
//       break;
//     case 'ArrowDown':
//       ElMessage.success('相机下3弧度');
//       emits('sendCameraKey', 'ArrowDown');
//       break;
//     case 'ArrowLeft':
//       ElMessage.success('相机左3弧度');
//       emits('sendCameraKey', 'ArrowLeft');
//       break;
//     case 'ArrowRight':
//       ElMessage.success('相机右3弧度');
//       emits('sendCameraKey', 'ArrowRight');
//       break;
//   }
  }
};


// 定义选中点的方法
const selectPoint = (index:number) => {
    selectedIndex.value = index
    actionPanelStore.index = index
    coordinates.value = `${points.value[index][0]},${points.value[index][1]}`

    console.log('选中的航点索引', coordinates.value);
};
watch(altitude,(newVal:number) => {
    actionPanelStore.altitude = newVal
    kmlPointStore.altitude = newVal
    kmlPointStore.relativeHeight = newVal
})
watch(coordinates,(newVal:string)=>{
    actionPanelStore.coordinates = newVal.split(',').map(Number)
})
const saveHeightAndCoord = () => {
    actionPanelStore.saveBaseInfo()
    ElMessage.success('保存成功')
}
// 在组件挂载时添加键盘事件监听器
onMounted(() => {
  window.addEventListener('keydown', handleKeyPress);
});

// 在组件卸载时移除监听器
onUnmounted(() => {
  window.removeEventListener('keydown', handleKeyPress);
});
</script>
<template>
<BorderBox8 style="position: absolute;font-family: 'Arial', sans-serif;background-color: rgba(49, 68, 83,0.8);top: 10px;left: 10px;padding: 10px;width:300px;height: 98%;border-radius: 8px;box-shadow: 0 4px 8px rgba(0, 0, 0, 0.1);z-index: 1;overflow-y: auto;">
<!-- <div class="editShape"> -->
    <div class="lineTitle">
        航线概览
    </div>
    <div class="lineInfo">
        <div class="infoItem">
            {{ info.pointsCount }}个
            <span>航点总数</span>
        </div>
        <div class="infoItem">
            {{ info.flyLength.toFixed(5) }}km
            <span>飞行里程</span>
        </div>
        <div class="infoItem">
            {{ info.flyTime[0] }}:{{ info.flyTime[1].toFixed(0) }}:{{ info.flyTime[2].toFixed(3) }}
            <span>飞行时长</span>
        </div>
    </div>
    <div class="flyPoint">
      <div class="pointItem" v-for="(item, index) in points " :key="'point-' + index" :class="{ selected: selectedIndex === index }" @click="selectPoint(index)">
      <div class="pointName">航点{{ index + 1 }}</div>
      <div style="text-align: center;">经度:{{ item[0] }} °</div>
      <div style="text-align: center;">纬度:{{ item[1] }} °</div>
      <div class="pointAction">
        <div>操作:</div>
        <!-- 阻止事件冒泡 -->
        <el-button type="primary" @click.stop="handleActionSelection(index)">负载云台及动作参数设置</el-button>
      </div>
    </div>
    </div>
    <div class="pointEditor">
        <div class="relative-altitude-setting">
            <label for="altitude" style="color: white;font-size: medium;font-weight: bold;margin: 5px;margin-bottom: 10px;">航点相对航高:</label>
            <el-input-number id="altitude" v-model="altitude" :min="20" :max="120" label="航点相对航高" />
        </div>
        <div class="map-navigation">
        <div class="coordinates-display">
        <el-input v-model="coordinates" readonly />
        </div>
        <div class="navigation-buttons">
        <el-button style="background-color: aliceblue; color: deepskyblue; font-size: 12px;margin: 3px;padding: 3px;width: 35px;" @click="moveUp">上(W)</el-button>
        <el-button style="background-color: aliceblue; color: deepskyblue; font-size: 12px;margin: 3px;padding: 3px;width: 35px;" @click="moveDown">下(S)</el-button>
        <el-button style="background-color: aliceblue; color: deepskyblue; font-size: 12px;margin: 3px;padding: 3px;width: 35px;" @click="moveLeft">左(A)</el-button>
        <el-button style="background-color: aliceblue; color: deepskyblue; font-size: 12px;margin: 3px;padding: 3px;width: 35px;" @click="moveRight">右(D)</el-button>
        </div>
        <el-button style="margin-top: 10px;" @click="saveHeightAndCoord">保存该航点经纬度及高程</el-button>
  </div>
    </div>
<!-- </div> -->
</BorderBox8>
</template>
<style scoped>
.editShape {
    position: absolute;
    font-family: 'Arial', sans-serif;
    background-color: rgba(49, 68, 83,0.8);
    top: 10px;
    left: 10px;
    padding: 10px;
    width:300px;
    height: 98%;
    border-radius: 8px;
    box-shadow: 0 4px 8px rgba(0, 0, 0, 0.1);
    z-index: 1;
}
.pointItem {
  cursor: pointer; /* 显示为可点击 */
}

.pointItem.selected {
    background-color: #f0f0f0; /* 选中时的背景色 */
    box-shadow: 3px 3px cyan;
    border-style:groove;
    border-width:5px;
    border-color: #333;
}
.map-navigation {
  display: flex;
  flex-direction: column;
  align-items: center;
}
.relative-altitude-setting {
  display: flex;
  flex-direction: column;
  align-items: center;
  margin-bottom: 20px;
}
.coordinates-display {
  margin-bottom: 20px;
}

.navigation-buttons {
  display: flex;
  justify-content: space-around;
  width: 100%;
}
.lineTitle {
    font-size: 18px;
    color: #fff;
    margin-bottom: 20px;
    font-weight: bold;
    text-align: center;
}

.lineInfo {
    display: flex;
    flex-wrap: wrap;
    gap: 10px;
    justify-content: space-between;
    max-height: 50%;
    overflow-y: auto;
}
.pointEditor{
    position: absolute;
    display: flex;
    flex-direction: column;
    align-items: center;
    bottom: 10px;
    margin: 5px;
    padding: 5px;
    border-radius: 5px;
    background-color: rgba(49, 68, 83,0.9);
    box-shadow: 3px 3px cyan;
    border-style:groove;
    border-width:5px;
    border-color: #333;
    width: 97%;
    height: 30%;
}
.infoItem {
    background-color: #fff;
    padding: 5px;
    border-radius: 6px;
    box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
    flex: 1;
    min-width: 50px;
}

.infoItem span {
    display: block;
    margin-top: 5px;
    font-size: 12px;
    color: #666;
}

.flyPoint {
    margin-top: 20px;
}

.pointItem {
    background-color: #fff;
    padding: 10px;
    border-radius: 6px;
    box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
    margin-bottom: 10px;
}

.pointName {
    font-size: 13px;
    text-align: center;
    color: #333;
    margin-bottom: 5px;
}

.pointAction {
    display: flex;
    gap: 10px;
}

.el-button {
    font-size: 12px;
    padding: 8px;
    margin-left: 5%;
    border-radius: 4px;
    color: #fff;
    background-color: #409eff;
    border-color: #409eff;
}

.el-button:hover {
    background-color: #66b1ff;
    border-color: #66b1ff;
}
</style>