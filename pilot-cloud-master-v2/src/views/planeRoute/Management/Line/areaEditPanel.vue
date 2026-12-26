<script setup>
import { ref,watch} from 'vue';
import minio from '../../../../components/minIO/minIO.vue'
import downloadRoute from '../../../../components/pilotRoute/LmakeSavePilotRoute.vue'
import shpTable from '../../../../components/shp/showShpTable.vue'
import useAreaStore from '@/store/editOrOnduty/area';
import useLineStore from '@/store/editOrOnduty/line';
import useModeChangeStore from './changeMode'
import { DRONE_TYPE } from '@/types/device';
import shpKmzMakers from '@/components/shp/downloadKMZFile.vue'
import handleClick from '@/utils/Generator/getKMZToGCJ02'
import { ElMessage } from 'element-plus';
import { getModifyRouter } from '@/utils/routeModel/ModifyModel'
import { gcj02towgs84 } from '@/vendors/coordtransform'
import obliquePhotography from './droneRoute/obliquePhotography.vue';
// gcj02转wgs84
const GCJ02ToWGS84System = (pointList) => {
    const wgs84Coords = pointList.map((coord) => gcj02towgs84(coord[0],coord[1]))
    return wgs84Coords
}
const settingHeight = ref(100)

const downloadKmz = (pointList) =>{
  if(pointList.length === 0){
    ElMessage.error('请先绘制航线')
    return
  }
  handleClick(pointList)
}
const areaStore = useAreaStore();
const lineStore = useLineStore();
const modeChangeStore = useModeChangeStore();

</script>
<template>
  <!-- 状态栏容器 -->
  <!-- <div class="status-bar"> -->
    <BorderBox13 style="position: absolute; top: 0.7%; right: 0px; font-family: 'Arial', sans-serif; background-color: color-mix(in srgb, var(--command-panel) 80%, transparent); padding: 10px; width:18.8%; height: 99%; border-radius: 8px; box-shadow: 0 4px 8px rgba(0, 0, 0, 0.1); overflow: hidden;overflow-y: auto;"> 
      <div class="statusBar">
        <div class="file">
            <!-- <downloadRoute/> -->
            <el-button type="primary" @click="downloadKmz(lineStore.pointList)" >下载航线文件</el-button>
            <minio/>
        </div>
        <div class="shp">
        <shpTable />
        </div>
        <div style="display: flex;align-items: center;justify-content: center;width: 91.4%;position:absolute;top: 20.5%;">
          <shpKmzMakers/>
          <el-button type="primary" style="margin-left: 3%;" @click="getModifyRouter(GCJ02ToWGS84System(areaStore.pointList),settingHeight)">生成模拟json</el-button>
        </div>
      </div>
      <div style="position: absolute;left: 0px;top: 22%;">
        <obliquePhotography/>
        <div>
          <el-button type="primary" @click="lineStore.toggleEdit" style="position:absolute;margin-left: 5%;width:40% ;bottom: 10px;z-index: 9px;">完成编辑</el-button>
          <el-button type="primary" @click="modeChangeStore.toggleMode" style="position:absolute;margin-left: 55%;width:40% ;bottom: 10px;z-index: 9px;">航区编辑</el-button>
        </div>
      </div>
    </BorderBox13>
</template>
<style scoped>
.statusBar {
  position: absolute;
  overflow-y: auto;
  text-align: center;
  top: 0px;
  left: -3px;
  width: 260px;
  height: 98%;
  opacity: 0.98;
  resize: none;
  overflow: hidden;
  /* border-radius: 8px; */  
  cursor: move;
  color: white;
}

.slider-demo-block {
  position: absolute;
  display: flex;
  flex-flow: wrap;
  top: 43%;
  width:90%;
  max-width: 600px;
  display: flex;
  align-items: center;
}
.slider-demo-block .slider .el-slider {
  margin-top: 0;
  margin-left: 10px;
}
.slider{
  position: absolute;
  display: flex;
  flex-flow: wrap;
  top: 50%;
  width:90%;
  max-width: 600px;
  display: flex;
  align-items: center;
}
.file{
  margin:5px;
  margin-top: 15px;
  display: flex;
  align-items: center;
  justify-content: center;
}
.info{
  padding-left:25px;
  text-align: left;
}
.shp{
  margin:5px;
  display: flex;
  align-items: center;
  justify-content: center;
  margin-top: 0px;
  left: -53px;
}
</style>