<script setup>
import { computed, onMounted, onUnmounted, ref, watch} from 'vue'
import { DRONE_TYPE } from '@/types/device';
import useKmlPointListStore from '@/store/pointFromKml/kmlPointList'
import { ElMessage } from 'element-plus';
import { useRouter } from 'vue-router'
import { Position } from '@element-plus/icons-vue'
import { plannedRoute, downloadKml } from '../routeFile'
import * as turf from '@turf/turf'
import { convertSecondsToTime } from '@/utils/times/secondTotime'

const router = useRouter()
const returnToList = () => {
    router.push({ name: 'LineM' })
}

const kmlPointStore = useKmlPointListStore()
const points = computed(() => kmlPointStore.pointFromKmlList)
const info = computed(() => {
  const flyLength = turf.length(turf.lineString(points.value), { units: 'kilometers' })
  const flyTime = convertSecondsToTime(Math.round(flyLength * 1000 / (velocity.value || 5)))
    .map(n => String(n).padStart(2, '0')).join(':')
  return { pointsCount:points.value.length, flyLength, flyTime }
})

// 无人机相片类型选择器
const photoDroneList = ref(['ir','wide'])
watch(photoDroneList, value => { kmlPointStore.checkList = value }, { immediate:true })
// 无人机速度滑块
const velocity = ref(5)
kmlPointStore.velocity = velocity.value
watch(velocity, (newVal) => {
    kmlPointStore.velocity = newVal
})
// 无人机高度滑块
const altitude = ref(kmlPointStore.heights[0] ?? 100)
kmlPointStore.altitude = altitude.value
watch(altitude, (newVal) => {
    kmlPointStore.altitude = newVal
    kmlPointStore.heights = points.value.map(() => newVal)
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
    kmlPointStore.droneType = newVal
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
    kmlPointStore.heightMode = newVal
})
// ellipsoidHeight
let ellipsoidHeight = ref()
watch(ellipsoidHeight, (newVal) => {
    kmlPointStore.ellipsoidHeight = newVal
})

let relativeHeight = ref()
watch(relativeHeight, (newVal) => {
    kmlPointStore.relativeHeight = newVal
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
    kmlPointStore.yawValue = newVal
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
    kmlPointStore.cameraPitchMode = newVal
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
    kmlPointStore.finishAction = newVal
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
watch(routeModel, (newVal) => {
    kmlPointStore.routerType = newVal
})
const selectedIndex = computed(() => kmlPointStore.selectedId)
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
  ElMessage.success('向西移动0.00001°');
}

function moveRight() {
  if (kmlPointStore.selectedId === -1) {
    ElMessage.warning('请先选择一个航点');
    return;
  }
  const [lat, lng] = kmlPointStore.pointFromKmlList[selectedIndex.value];
  kmlPointStore.pointFromKmlList[selectedIndex.value] = [lat + 0.00001, lng];
  kmlPointStore.RestorePointList();
  ElMessage.success('向东移动0.00001°');
}

// defineEmits是一个用于定义组件可以触发的自定义事件的函数
const emits = defineEmits(['sendKey', 'sendCameraKey']);
const handleKeyPress = (event) => {
  if (event.target.closest?.('input, textarea, select, [contenteditable]')) return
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
    kmlPointStore.saveEditedRouterInfo()
    ElMessage.success('预览设置已保存在本机')
}
const downloadPreview = () => {
    const coords = points.value.map(([x,y], i) => [x, y, kmlPointStore.heights[i]])
    const file = plannedRoute(coords, altitude.value, heightMode.value)
    downloadKml(file.line, kmlPointStore.routeName.replace(/\.km[lz]$/i, ''))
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
<aside class="preview-options command-controls">
    <div class="lineTitle">
        <strong :title="kmlPointStore.routeName">{{ kmlPointStore.routeName }}</strong>
        <el-button @click="save">保存到本机</el-button>
        <el-button type="primary" @click="returnToList">返回</el-button>
    </div>
    <el-divider />
    <div class="lineRouteInfo">
        <div class="infoRouteItem">
            {{ info.pointsCount }}个
            <span>航点总数</span>
        </div>
        <div class="infoRouteItem">
            {{ info.flyLength.toFixed(2) }}km
            <span>飞行里程</span>
        </div>
        <div class="infoRouteItem">
            {{ info.flyTime }}
            <span>预计时长</span>
        </div>
    </div>
    <div class="lineInfo">
        <div class="infoItem">
            <div class="infoName">
                航线模式
            </div>
            <el-select popper-class="command-controls"
                v-model="routeModel"
                placeholder="默认相对高度"
                size="small"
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
            <el-select popper-class="command-controls"
                v-model="droneType"
                placeholder="DJI Cloud支持机型"
                size="small"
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
            <el-select popper-class="command-controls"
                v-model="heightMode"
                placeholder="默认相对高度"
                size="small"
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
                椭球高度（m）
            </div>
            <el-input
            v-model="ellipsoidHeight"
            placeholder="填写椭球高度"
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
                飞行速度（m/s）
            </div>
            <div class="slider-demo-block">
                <el-slider v-model="velocity" show-input :min=1 :max=15 :step="1" size="small" />
            </div>
        </div>
        <div class="infoItem">
            <div class="infoName">
                飞行高度（m）
            </div>
            <div class="slider-demo-block">
                <el-slider v-model="altitude" show-input :min=20 :max=120 size="small" />
            </div>
        </div>
        <div class="infoItem">
            <div class="infoName">
                飞行器偏航角模式
            </div>
            <el-select popper-class="command-controls"
                v-model="yawValue"
                placeholder="建议沿航线方向"
                size="small"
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
            <el-select popper-class="command-controls"
                v-model="cameraPitchMode"
                placeholder="建议依照每个航点设置"
                size="small"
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
            <el-select popper-class="command-controls"
                v-model="finishAction"
                placeholder="选择完成动作"
                size="small"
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
        <el-button @click="moveUp">上(W)</el-button>
        <el-button @click="moveDown">下(S)</el-button>
        <el-button @click="moveLeft">左(A)</el-button>
        <el-button @click="moveRight">右(D)</el-button>
        </div>
    <el-button type="primary" class="download" @click="downloadPreview">下载预览航线 KML</el-button>
</aside>
</template>

<style scoped>
.preview-options {
  min-width:0; padding:16px; background:var(--command-panel); color:var(--command-text);
  overflow:auto; scrollbar-width:thin; font:13px/1.5 "Microsoft YaHei UI",sans-serif;
}
.lineTitle,.lineRouteInfo,.navigation-buttons { display:flex; align-items:center; gap:6px; }
.lineTitle strong { flex:1; overflow:hidden; text-overflow:ellipsis; white-space:nowrap; font-size:15px; }
.lineRouteInfo,.navigation-buttons { justify-content:space-between; text-align:center; margin:14px 0; }
.infoRouteItem { flex:1; font-variant-numeric:tabular-nums; font-size:14px; }
.infoRouteItem span { display:block; margin:3px 0; font-size:12px; color:var(--command-muted); }
.el-divider { margin:12px 0; }
.infoItem { margin:12px 0; }
.infoName { margin-bottom:5px; }
.el-checkbox-group { display:grid; grid-template-columns:1fr 1fr; }
.el-button { margin:0; padding:0 10px; font-size:13px; }
.download { width:100%; }
</style>
