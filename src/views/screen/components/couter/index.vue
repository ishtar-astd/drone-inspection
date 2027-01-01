<template>
  <div class="box8">
    <div class="title">
      <p>数据统计</p>
      <img src="../../images/dataScreen-title.png" alt="">
    </div>
    <div class="charts" ref="charts"></div>
  </div>
</template>
  
<script setup lang="ts">
import { findingCounts, useBuildingInspection, reviewStates } from '@/store/buildingInspection'
const inspection = useBuildingInspection()
import * as echarts from 'echarts';
import { ref, onMounted } from 'vue';
//获取DOM节点
let charts = ref();
//组件挂载完毕
onMounted(() => {
  //一个容器可以同时展示多种类型的图形图标
  let mychart = echarts.init(charts.value);
  const counts = new Map(findingCounts(inspection.findings, 'status').map(item => [item.name, item.value]));
  const option: echarts.EChartsOption = {
    title: {
      text: '核查处理统计',
      textStyle:{
        color:'white'
      }
    },
    radar: {
      // shape: 'circle',
      indicator: reviewStates.map(name => ({ name, max: Math.max(1, inspection.findings.length) }))
    },
    series: [
      {
        name: '核查状态',
        type: 'radar',
        data: [{ value: reviewStates.map(name => counts.get(name) ?? 0), name: '建筑线索' }]
      }
    ]
  };
  //设置配置项
  mychart.setOption(option)
})
</script>
  
<style scoped lang="scss">
.box8 {
  width: 100%;
  height: 100%;
  background: url(../../images/dataScreen-main-cb.png) no-repeat;
  background-size: 100% 100%;
  margin-top: 20px;

  .title {
    p {
      color: white;
      font-size: 18px;
    }
  }

  .charts {
    height: calc(100% - 30px);
  }

}
</style>
