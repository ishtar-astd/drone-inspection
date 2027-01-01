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
  <aside class="planner command-controls">
    <h2>航区编辑</h2>
    <section>
      <el-button @click="downloadKmz(lineStore.pointList)">下载航线文件</el-button>
      <minio/>
      <shpTable/>
      <shpKmzMakers/>
      <el-button @click="getModifyRouter(GCJ02ToWGS84System(areaStore.pointList),settingHeight)">导出模拟 JSON</el-button>
    </section>
    <obliquePhotography/>
    <footer>
      <el-button @click="modeChangeStore.toggleMode">切换航线</el-button>
      <el-button type="primary" @click="lineStore.toggleEdit">完成编辑</el-button>
    </footer>
  </aside>
</template>
<style scoped>
.planner { min-width:0; overflow-y:auto; padding:16px; color:var(--command-text); background:var(--command-panel); }
h2 { margin:0 0 16px; font-size:18px; }
section,footer,section :deep(.shp) { display:grid; grid-template-columns:1fr 1fr; gap:8px; }
section :deep(.shp) { grid-column:1/-1; }
section :deep(.showShp) { position:static; }
section :deep(.el-upload) { width:100%; }
section :deep(button),footer button { margin:0 !important; left:0 !important; width:100% !important; min-width:0; padding:5px; font-size:13px; }
footer { position:sticky; bottom:0; background:var(--command-panel); padding-top:10px; }
</style>
