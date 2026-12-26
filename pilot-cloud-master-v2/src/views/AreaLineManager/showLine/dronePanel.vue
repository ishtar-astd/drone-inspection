<script setup>
import { onMounted, onUnmounted, ref, watch} from 'vue'
import { BorderBox8 } from '@kjgl77/datav-vue3';
import { DRONE_TYPE } from '@/types/device';
import useKmlPointListStore from '@/store/pointFromKml/kmlPointList'
import { ElMessage } from 'element-plus';
import { useRouter } from 'vue-router'
import * as turf from '@turf/turf'
import { convertSecondsToTime } from '@/utils/times/secondTotime'

const router = useRouter()
const goToHome = () => {
    router.push('/home')
}

let info = ref({
        pointsCount: 0,
        flyLength: 0,
        flyTime:[0,0,0]
})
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
const kmlPointStore = useKmlPointListStore()
var points = ref([])
if(kmlPointStore.pointFromKmlList.length) {
  points.value = kmlPointStore.pointFromKmlList
}
else {
  points.value = changePoints.value
}
// total
if(points.value.length) {
    var toatlPoint = turf.lineString(points.value)
    var totalLength = turf.length(toatlPoint, { units: 'miles' })
    info.value.pointsCount = points.value.length
    info.value.flyLength = totalLength
    let times = totalLength *1000 / 5 
    info.value.flyTime = convertSecondsToTime(times)
}

const kmlPointListStore = useKmlPointListStore()
// 无人机相片类型选择器
const checkList = ref(['ir','wide'])
watch(checkList, (newVal) => {
    kmlPointListStore.checkList = newVal
})
// 无人机速度滑块
const velocity = ref(0)
watch(velocity, (newVal) => {
    kmlPointListStore.velocity = newVal
})
// 无人机高度滑块
const altitude = ref(0)
watch(altitude, (newVal) => {
    kmlPointListStore.altitude = newVal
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
    kmlPointListStore.droneType = newVal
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
    kmlPointListStore.heightMode = newVal
})
// ellipsoidHeight
let ellipsoidHeight = ref()
watch(ellipsoidHeight, (newVal) => {
    kmlPointListStore.ellipsoidHeight = newVal
})

let relativeHeight = ref()
watch(relativeHeight, (newVal) => {
    kmlPointListStore.relativeHeight = newVal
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
    kmlPointListStore.yawValue = newVal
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
    kmlPointListStore.cameraPitchMode = newVal
})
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
    kmlPointListStore.finishAction = newVal
})
// 无人机航线模式
let routeModel = ref('point')
let routeModelOptions = [
  {
    value: 'point',
    label: '航点航线'
  },
  {
    value: 'area',
    label: '航区航线'
  },
  {
    value: 'oblique_photography',
    label: '倾斜摄影'
  },
  {
    value:'three_dimensional_modeling',
    label: '三维建模'
  }
]
const photoDroneList = ref(['ir','wide'])
watch(routeModel, (newVal) => {
    kmlPointListStore.routerType = newVal
})
const selectedIndex = ref(-1);
selectedIndex.value = kmlPointStore.selectedId
watch(() => kmlPointStore.selectedId, (newVal) => {
  console.log("selectedIdChange", newVal);
  selectedIndex.value = newVal;
});
const coordinates = ref('0.000000, 0.000000');
if (kmlPointStore.pointFromKmlList.length) {
  coordinates.value = `${kmlPointStore.pointFromKmlList[0][0].toFixed(5)},${kmlPointStore.pointFromKmlList[0][1].toFixed(5)}`;
} else if (changePoints.value.length) {
  coordinates.value = `${changePoints.value[0][0].toFixed(5)},${changePoints.value[0][1].toFixed(5)}`;
}
watch(() => kmlPointStore.selectedId, (newVal) => {
  console.log("selectedIdChange", newVal);
  selectedIndex.value = newVal;

  // 更新 coordinates.value 为当前选中的航点位置
  if (newVal !== -1 && kmlPointStore.pointFromKmlList.length > newVal) {
    const selectedPoint = kmlPointStore.pointFromKmlList[newVal];
    coordinates.value = `${selectedPoint[0].toFixed(5)},${selectedPoint[1].toFixed(5)}`;
  }
});
function moveUp() {
  if (kmlPointStore.selectedId === -1) {
    ElMessage.warning('请先选择一个航点');
    return;
  }
  const [lat, lng] = kmlPointStore.pointFromKmlList[selectedIndex.value];
  kmlPointStore.pointFromKmlList[selectedIndex.value] = [lat, lng + 0.00001];
  kmlPointStore.RestorePointList();
  ElMessage.success('向北移动0.00001°');
}

function moveDown() {
  if (kmlPointStore.selectedId === -1) {
    ElMessage.warning('请先选择一个航点');
    return;
  }
  const [lat, lng] = kmlPointStore.pointFromKmlList[selectedIndex.value];
  kmlPointStore.pointFromKmlList[selectedIndex.value] = [lat, lng - 0.00001];
  kmlPointStore.RestorePointList();
  ElMessage.success('向南移动0.00001°');
}

function moveLeft() {
  if (kmlPointStore.selectedId === -1) {
    ElMessage.warning('请先选择一个航点');
    return;
  }
  const [lat, lng] = kmlPointStore.pointFromKmlList[selectedIndex.value];
  kmlPointStore.pointFromKmlList[selectedIndex.value] = [lat - 0.00001, lng];
  kmlPointStore.RestorePointList();
  ElMessage.success('向东移动0.00001°');
}

function moveRight() {
  if (kmlPointStore.selectedId === -1) {
    ElMessage.warning('请先选择一个航点');
    return;
  }
  const [lat, lng] = kmlPointStore.pointFromKmlList[selectedIndex.value];
  kmlPointStore.pointFromKmlList[selectedIndex.value] = [lat + 0.00001, lng];
  kmlPointStore.RestorePointList();
  ElMessage.success('向西移动0.00001°');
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
  }
};
// 保存至本地，根据后续业务需求来确定是否存储数据库
const save = () => {
    ElMessage.success('保存成功')
    kmlPointListStore.saveEditedRouterInfo()
}
const downloadKmz = () => {
    ElMessage.success('下载成功')
}
// 在组件挂载时添加键盘事件监听器
onMounted(() => {
  window.addEventListener('keydown', handleKeyPress)
});

// 在组件卸载时移除监听器
onUnmounted(() => {
  window.removeEventListener('keydown', handleKeyPress)
});
</script>
<template>
<BorderBox8 style="position: absolute;top: 10px;right: 10px;font-family: 'Arial', sans-serif;background-color: rgba(49, 68, 83,0.8);padding: 10px;width:280px;height: 98%;border-radius: 8px;box-shadow: 0 4px 8px rgba(0, 0, 0, 0.1);overflow: hidden;z-index: 1;overflow-y: auto;">
<!-- <div class="editShape"> -->
    <div class="lineTitle">
        广兰大道418号
        <el-button type="primary" @click="save">保存</el-button>
        <el-button type="primary" @click="goToHome">返回</el-button>
    </div>
    <el-divider />
    <div class="lineRouteInfo">
        <div class="infoRouteItem">
            {{ info.pointsCount }}个
            <span>航点总数</span>
        </div>
        <div class="infoRouteItem">
            {{ info.flyLength.toFixed(5) }}km
            <span>飞行里程</span>
        </div>
        <div class="infoRouteItem">
            {{ info.flyTime[0] }}:{{ info.flyTime[1].toFixed(0) }}:{{ info.flyTime[2].toFixed(3) }}
            <span>飞行时长</span>
        </div>
    </div>
    <div class="lineInfo">
        <div class="infoItem">
            <div class="infoName">
                航线模式
            </div>
            <el-select
                v-model="routeModel"
                placeholder="默认相对高度"
                size="small"
                style="width: 240px"
                >
                <el-option
                    v-for="item in routeModelOptions"
                    :key="item.value"
                    :label="item.label"
                    :value="item.value"
                />
            </el-select>
        </div>  
        <div class="infoItem">
            <div class="infoName">
                机型
            </div>
            <el-select
                v-model="droneType"
                placeholder="DJI Cloud支持机型"
                size="small"
                style="width: 240px"
                >
                <el-option
                    v-for="item in droneTypeOptions"
                    :key="item.value"
                    :label="item.label"
                    :value="item.value"
                />
            </el-select>
        </div>
        <div class="infoItem">
            <div class="infoName">
                高度模式
            </div>
            <el-select
                v-model="heightMode"
                placeholder="默认相对高度"
                size="small"
                style="width: 240px"
                >
                <el-option
                    v-for="item in heightModeOptions"
                    :key="item.value"
                    :label="item.label"
                    :value="item.value"
                />
            </el-select>
        </div>  
        <div class="infoItem">
            <div class="infoName">
                设置椭球高高度
            </div>
            <el-input
            v-model="ellipsoidHeight"
            style="width: 240px;height: 25px;"
            placeholder="椭球高ellipsoidHeight(m)"
            :disabled="heightMode !== 'absolute'"
            :prefix-icon="Position"
            />
        </div>
        <div class="infoItem">
            <div class="infoName">
                设置航点相对高度
            </div>
            <el-input
            v-model="relativeHeight"
            style="width: 240px;height: 25px;"
            placeholder="相对高度(m)"
            :prefix-icon="Position"
            />
        </div>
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
        <div class="infoItem">
            <div class="infoName">
                飞行速度
            </div>
            <div class="slider-demo-block">
                <el-slider v-model="velocity" show-input :min=1 :max=15 :step="1" size="small" />
            </div>
        </div>
        <div class="infoItem">
            <div class="infoName">
                飞行高度
            </div>
            <div class="slider-demo-block">
                <el-slider v-model="altitude" show-input :min=20 :max=120 size="small" />
            </div>
        </div>
        <div class="infoItem">
            <div class="infoName">
                飞行器偏航角模式
            </div>
            <el-select
                v-model="yawValue"
                placeholder="建议沿航线方向"
                size="small"
                style="width: 240px"
                >
                <el-option
                    v-for="item in yawOptions"
                    :key="item.value"
                    :label="item.label"
                    :value="item.value"
                />
            </el-select>
        </div>
        <div class="infoItem">
            <div class="infoName">
                云台俯仰控制模式
            </div>
            <el-select
                v-model="cameraPitchMode"
                placeholder="建议依照每个航点设置"
                size="small"
                style="width: 240px"
                >
                <el-option
                    v-for="item in cameraPitchModeOptions"
                    :key="item.value"
                    :label="item.label"
                    :value="item.value"
                />
            </el-select>
        </div>
        <div class="infoItem">
            <div class="infoName">
                无人机完成动作
            </div>
            <el-select
                v-model="finishAction"
                placeholder="若飞行器退出了航线模式且进入失控状态，则会优先执行失控动作"
                size="small"
                style="width: 240px"
                >
                <el-option
                    v-for="item in finishActionOptions"
                    :key="item.value"
                    :label="item.label"
                    :value="item.value"
                />
            </el-select>
        </div>
    </div>
    <div class="navigation-buttons">
        <el-button style="background-color: aliceblue; color: deepskyblue; font-size: 12px;margin: 3px;padding: 3px;width: 35px;" @click="moveUp">上(W)</el-button>
        <el-button style="background-color: aliceblue; color: deepskyblue; font-size: 12px;margin: 3px;padding: 3px;width: 35px;" @click="moveDown">下(S)</el-button>
        <el-button style="background-color: aliceblue; color: deepskyblue; font-size: 12px;margin: 3px;padding: 3px;width: 35px;" @click="moveLeft">左(A)</el-button>
        <el-button style="background-color: aliceblue; color: deepskyblue; font-size: 12px;margin: 3px;padding: 3px;width: 35px;" @click="moveRight">右(D)</el-button>
        </div>
    <div class="saveMana">
        <el-button type="primary" @click="downloadKmz" style="width:100px">下载航线文件</el-button>
    </div>
<!-- </div> -->
</BorderBox8>
</template>
<style scoped>
.editShape {
    position: absolute;
    top: 10px;
    right: 10px;
    font-family: 'Arial', sans-serif;
    background-color: rgba(49, 68, 83,0.8);
    padding: 10px;
    width:280px;
    height: 98%;
    border-radius: 8px;
    box-shadow: 0 4px 8px rgba(0, 0, 0, 0.1);
    overflow: hidden;
    z-index: 99;
    overflow: hidden;
}
.flyModelChange{
    text-align: center;
    margin-bottom: 5px;
}
.navigation-buttons {
  display: flex;
  justify-content: space-around;
  width: 100%;
}
.lineTitle {
    font-size: 15px;
    color: #fff;
    margin-bottom: 10px;
    font-weight: bold;
    text-align: center;
}

.lineInfo {
    position: relative;
    padding: 5px;
    width: 250px;
    border-radius:5px;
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
    color: white;
    text-align: left;
    margin-bottom: 5px;
}
.infoItem span {
    display: block;
    margin-top: 5px;
    font-size: 10px;
    color: #666;
}
.lineRouteInfo {
    display: flex;
    flex-wrap: wrap;
    gap: 10px;
    justify-content: space-between;
    max-height: 50%;
    overflow-y: auto;
}
.infoRouteItem {
    background-color: #fff;
    padding: 5px;
    border-radius: 6px;
    box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
    flex: 1;
    min-width: 50px;
}
span {
    display: block;
    margin-top: 5px;
    font-size: 12px;
    color: #666;
}
.saveMana{
    position: absolute;
    right:75px;
    bottom: 5px;

}
.el-divider {
    margin: 5px;
}
.el-button {
    margin-left: 10px;
    font-size: 12px;
    font-weight: bold;
    padding: 10px;
    border-radius: 4px;
    color: #fff;
    background-color: #409eff;
    border-color: #409eff;
}

.el-button:hover {
    background-color: #66b1ff;
    border-color: #10549e;
}
.slider-demo-block {
  max-width: 600px;
}

.el-slider {
  margin-top: 20px;
}

.el-slider:first-child {
  margin-top: 0;
}
.example-showcase .el-dropdown + .el-dropdown {
  margin-left: 15px;
}
.example-showcase .el-dropdown-link {
  cursor: pointer;
  color: var(--el-color-primary);
  display: flex;
  align-items: center;
}
</style>