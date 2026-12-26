<script setup>
import { ref, reactive,watch } from 'vue'
import useActionPanelStore from '@/store/pointFromKml/panel/actionPanel'
import { ElMessage } from 'element-plus'
const actionPanelStore = useActionPanelStore()
// 航点执行动作
var actionType = ref('takePhoto')
watch(() => actionType.value, (newVal) => {
    actionPanelStore.actionType = newVal
})
// 负载设置公共模板
// 拍照
var takePhotoCollection = reactive({
  index: null,
  actionId: null,
  payloadType: 'takePhoto',
  // 拍照参数
  payloadPositionIndex: 0, // 相机负载位置
  // fileSuffix: `point${takePhotoCollection.index}`, // 为生成媒体文件命名时将额外附带该后缀。
  fileSuffix: '', // 为生成媒体文件命名时将额外附带该后缀。
  // 图片格式列表-demo未提供
  payloadLensIndex: [], // zoom: 存储变焦镜头拍摄照片 wide: 存储广角镜头拍摄照片 ir: 存储红外镜头拍摄照片 narrow_band: 存储窄带镜头拍摄照片 visable：可见光照片
  // 是否使用全局存储类型-demo未提供
  useGlobalPayloadLensIndex: null, // 0使用，1不使用
})
watch(() => takePhotoCollection, (newVal) => {
    actionPanelStore.actionId = newVal.actionId
    actionPanelStore.fileSuffix = newVal.fileSuffix
    actionPanelStore.payloadPositionIndex = newVal.payloadPositionIndex
})
// 开始直播
var startRecordCollection = reactive({
  index: null,
  actionId: null,
  payloadType: 'startRecord',
  // 拍照参数
  payloadPositionIndex: 0, // 相机负载位置
   // fileSuffix: `point${takePhotoCollection.index}`, // 为生成媒体文件命名时将额外附带该后缀。
   fileSuffix: '', // 为生成媒体文件命名时将额外附带该后缀。
  // 图片格式列表-demo未提供
  payloadLensIndex: [], // zoom: 存储变焦镜头拍摄照片 wide: 存储广角镜头拍摄照片 ir: 存储红外镜头拍摄照片 narrow_band: 存储窄带镜头拍摄照片 visable：可见光照片
  // 是否使用全局存储类型-demo未提供
  useGlobalPayloadLensIndex: null, // 0使用，1不使用
})
watch(() => startRecordCollection, (newVal) => {
    actionPanelStore.actionId = newVal.actionId
    actionPanelStore.fileSuffix = newVal.fileSuffix
    actionPanelStore.payloadPositionIndex = newVal.payloadPositionIndex
})
// 云台转动
var gimbalRotateCollection = reactive({
  index: null,
  actionId: null,
  payloadType: 'gimbalRotate',
  payloadPositionIndex: 0,
  gimbalHeadingYawBase: 'north', // 暂不修改
  gimbalRotateMode: 'absoluteAngle', // 暂不修改 absoluteAngle：绝对角度，相对于正北方的角度
  gimbalPitchRotateEnable: null, // 0不启用，1启用
  gimbalPitchRotateAngle: null, // 云台俯仰角度,不同云台可转动范围不同
  gimbalRollRotateEnable: null, // 0不启用，1启用
  gimbalRollRotateAngle: null, // 云台横滚角度,不同云台可转动范围不同
  gimbalYawRotateEnable: null, // 0不启用，1启用
  gimbalYawRotateAngle: null, // 云台偏航角度,不同云台可转动范围不同
})
// 俯仰角
let isSetPitch = ref(0)
let setPitchOption = [
  {
    value: 1,
    label: '使用'
  },
  {
    value: 0,
    label: '不使用'
  }
]

// 滚动角
let isSetRoll = ref(0)
let setRollOption = [
  {
    value: 1,
    label: '使用'
  },
  {
    value: 0,
    label: '不使用'
  }
]

// 偏航角
let isSetYaw = ref(0)
let setYawOption = [
  {
    value: 1,
    label: '使用'
  },
  {
    value: 0,
    label: '不使用'
  }
]
watch(() => isSetPitch, (newVal) => {
    gimbalRotateCollection.gimbalPitchRotateEnable = newVal
})
watch(() => isSetRoll, (newVal) => {
    gimbalRotateCollection.gimbalRollRotateEnable = newVal
})
watch(() => isSetYaw, (newVal) => {
    gimbalRotateCollection.gimbalYawRotateEnable = newVal
})
watch(() => gimbalRotateCollection, (newVal) => {
    actionPanelStore.actionId = newVal.actionId
    actionPanelStore.gimbalPitchRotateEnable = newVal.gimbalPitchRotateEnable
    actionPanelStore.gimbalPitchRotateAngle = newVal.gimbalPitchRotateAngle
    actionPanelStore.gimbalRollRotateEnable = newVal.gimbalRollRotateEnable
    actionPanelStore.gimbalRollRotateAngle = newVal.gimbalRollRotateAngle
    actionPanelStore.gimbalYawRotateEnable = newVal.gimbalYawRotateEnable
    actionPanelStore.gimbalYawRotateAngle = newVal.gimbalYawRotateAngle
})

const finishedSetting = () => {
    actionPanelStore.isSetting = false
    actionPanelStore.saveActionGroup()
    ElMessage.success("完成该航点设置")
}
</script>

<template>
  <div class="actionPanel">
    <el-form :model="actionSettingCollection" style="max-width: 600px">
      <div style="font-size: 20px;text-align: center;font-weight: bold;margin: 5px;margin-bottom: 10px;">航点{{ actionPanelStore.index + 1 }}动作设置</div>
      <el-form-item label="航点执行动作" label-position="right">
        <el-radio-group v-model="actionType">
          <el-radio-button value="takePhoto">摄像</el-radio-button>
          <el-radio-button value="startRecord">录制</el-radio-button>
          <el-radio-button value="gimbalRotate">云台旋转</el-radio-button>
        </el-radio-group>
      </el-form-item>
      <div v-if="actionType === 'takePhoto'">
        <el-form-item label="执行id(整数)" label-position="left">
          <el-input v-model="takePhotoCollection.actionId" placeholder="按需求从0起,有顺序禁止重复"/>
        </el-form-item>
        <el-form-item label="摄像文件后缀" label-position="left">
          <el-input v-model="takePhotoCollection.fileSuffix" />
        </el-form-item>
        <el-button @click="finishedSetting">完成设置</el-button>
      </div>
      <div v-if="actionType === 'startRecord'">
        <el-form-item label="执行id(整数)" label-position="left">
          <el-input v-model="startRecordCollection.actionId" placeholder="按需求从0起,有顺序,禁止重复" />
        </el-form-item>
        <el-form-item label="摄像文件后缀" label-position="left">
          <el-input v-model="startRecordCollection.fileSuffix" />
        </el-form-item>
        <el-button @click="finishedSetting">完成设置</el-button>
      </div>
      <div v-if="actionType === 'gimbalRotate'">
        <el-form-item label="执行id(整数)" label-position="left">
          <el-input v-model="gimbalRotateCollection.index" placeholder="按需求从0起,有顺序,禁止重复"/>
        </el-form-item>
        <el-form-item label="是否启用俯仰角" label-position="left">
          <el-select v-model="isSetPitch" placeholder="请选择" size="small">
            <el-option v-for="item in setPitchOption" :key="item.value" :label="item.label" :value="item.value" />
          </el-select>
        </el-form-item>
        <el-form-item label="设置俯仰角大小" label-position="left">
          <el-input
            v-model="gimbalRotateCollection.gimbalPitchRotateAngle"
            :disabled="isSetPitch === 0"
            type="number"
            :min="-90"
            :max="0"
          />
        </el-form-item>
        <el-form-item label="是否启用滚动角" label-position="left">
          <el-select v-model="isSetRoll" placeholder="请选择" size="small">
            <el-option v-for="item in setRollOption" :key="item.value" :label="item.label" :value="item.value" />
          </el-select>
        </el-form-item>
        <el-form-item label="设置滚动角大小" label-position="left">
          <el-input
            v-model="gimbalRotateCollection.gimbalRollRotateAngle"
            :disabled="isSetRoll === 0"
            type="number"
            :min="-180"
            :max="180"
          />
        </el-form-item>
        <el-form-item label="是否启用航偏角" label-position="left">
          <el-select v-model="isSetYaw" placeholder="请选择" size="small">
            <el-option v-for="item in setYawOption" :key="item.value" :label="item.label" :value="item.value" />
          </el-select>
        </el-form-item>
        <el-form-item label="设置航偏角大小" label-position="left">
          <el-input
            v-model="gimbalRotateCollection.gimbalYawRotateAngle"
            :disabled="isSetYaw === 0"
            type="number"
            :min="-90"
            :max="90"
          />
        </el-form-item>
        <el-button @click="finishedSetting">完成设置</el-button>
      </div>
    </el-form>
  </div>
</template>

<style scoped>
.el-button {
    font-size: 14px;
    padding: 5px;
    margin-left: 5%;
    width: 280px;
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
