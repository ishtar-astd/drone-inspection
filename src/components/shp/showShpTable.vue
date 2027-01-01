<script setup>
import { ElMessage } from 'element-plus';
import { ref, watch } from 'vue';
import * as shapefile from "shapefile";
import useShapefileStore from '@/store/editOrOnduty/shapefile'
const shapefileStore = useShapefileStore()
const uploadRef = ref(null);
const geojsonArr = ref([]);
const pointInfo = ref([]); // 表格数据，基于点
const dialogTableVisible = ref(false); // 定义对话框可见性变量

const fileChange = (param) => {
  console.log(param.file);
  uploadRef.value.clearFiles();

  const reader = new FileReader();
  const fileData = param.file;
  reader.readAsArrayBuffer(fileData);

  reader.onload = function () {
    shapefile.open(this.result)
      .then((source) => {
        const log = (result) => {
          if (result.done) {
            return;
          }
          const json = result.value;
          geojsonArr.value.push(json);
          return source.read().then(log);
        };
        ElMessage.success('shp文件解析成功!');
        shapefileStore.state = false
        source.read().then(log);
      })
      .catch((error) => {
        console.error(error.stack);
        ElMessage.error("读取shp文件失败");
      });
  };
};

// 观察 geojsonArr 的变化，并更新 pointInfo
watch(geojsonArr, (newVal) => {
  const points = [];
  newVal.forEach((feature) => {
    shapefileStore.setPointsFromShapefile(feature.geometry.coordinates);
    if (feature.geometry.type === 'Polygon') {
      // 对于 Polygon，提取外环的点数据
      const exteriorRing = feature.geometry.coordinates[0];
      exteriorRing.forEach((point) => {
        points.push({
          uid: `P-${points.length + 1}`,
          extendType: feature.geometry.type,
          type: 'point',
          coord: `${point[1]},${point[0]}` // 通常坐标格式为经度，纬度
        });
      });
    } else if (feature.geometry.type === 'MultiPolygon') {
      // 对于 MultiPolygon，提取每个 Polygon 的外环点数据
      feature.geometry.coordinates.forEach((polygon) => {
        polygon[0].forEach((point) => {
          points.push({
            uid: `P-${points.length + 1}`,
            extendType: feature.geometry.type,
            type: 'point',
            coord: `${point[1]},${point[0]}` // 通常坐标格式为经度，纬度
          });
        });
      });
    }else if(feature.geometry.type === 'Point'){
      // 对于 Point，直接提取点数据
      points.push({
        uid: `P-${points.length + 1}`,
        extendType:'point',
        type: 'point',
        coord: `${feature.geometry.coordinates[1]},${feature.geometry.coordinates[0]}` // 通常坐标格式为经度，纬度
      });
    }else{
      let i = 1
      feature.geometry.coordinates.forEach((polyline) => {
          points.push({
            uid: `P-${i++}`,
            extendType: feature.geometry.type,
            type: 'point',
            coord: `${polyline[1]},${polyline[0]}` // 通常坐标格式为经度，纬度
          });
        });
    }
    // 添加其他几何类型的处理
  });
  pointInfo.value = points;
  console.log(points);
}, { deep: true });
</script>
<template>
  <div class="shp">
    <div class="fileUpload">
      <el-upload
        ref="uploadRef"
        action="111111"
        :limit="1"
        :file-list="[]"
        accept=".shp"
        :http-request="fileChange"
        :auto-upload="true">
        <el-button slot="trigger" size="default" type="primary" style="width: 96%;margin-left: -12%;">上传shapefile</el-button>
      </el-upload>
    </div>
    <div class="showShp">
      <el-button type="primary"  @click="dialogTableVisible = true" style="width: 112%;margin-left: -8%;" >查看属性表</el-button>
    </div>
    <el-dialog v-model="dialogTableVisible" class="command-dialog shp-attributes" append-to-body title="Shapefile 属性表" width="min(576px,94vw)">
      <el-table :data="pointInfo" max-height="62vh" empty-text="请先导入 Shapefile 文件">
        <el-table-column prop="uid" label="ID" width="100"></el-table-column>
        <el-table-column prop="extendType" label="所处要素类型" width="150"></el-table-column>
        <el-table-column prop="type" label="类型" width="80"></el-table-column>
        <el-table-column prop="coord" label="坐标" width="171"></el-table-column>
      </el-table>
    </el-dialog>
  </div>
</template>
<style scoped>
.shp {
  position: relative;
  align-items: center;
  justify-content: start; /* 修改为开始对齐，使按钮靠左显示 */
  width: 100%; /* 确保父容器宽度 */
  
}

.fileUpload .showShp {
  position: absolute;
  align-items: center;
}
.showShp{
  position: absolute;
  align-items: center;
  /* left: 124px; */
  left: 184px;
  top: 0px;
}
</style>