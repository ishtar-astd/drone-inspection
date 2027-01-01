<template>
  <div class="box1">
    <div class="title">
      <p>核查状态</p>
      <img src="../../images/dataScreen-title.png" alt="">
    </div>

    <!-- <div class="sex">
      <div class="man">
        <img src="../../images/svg/shebei.svg" alt="">
      </div>
      <div class="women">
        <img src="../../images/woman.png" alt="">
      </div>
    </div> -->

    <!-- <div class="rate">
      <p>男士58%</p>
      <p>女士42%</p>
    </div> -->
    <div class="charts" ref='charts'></div>
  </div>
</template>

<script setup lang="ts">
import { useBuildingInspection, reviewStates } from '@/store/buildingInspection'
const inspection = useBuildingInspection()
import { ref, onMounted } from 'vue';
import * as echarts from 'echarts';
//获取图形图标的DOM节点
let charts = ref();
onMounted(() => {
  //初始化echarts实例
  let mycharts = echarts.init(charts.value);
  //设置配置项

const labelSetting: echarts.BarSeriesOption['label'] = {
  show: true,
  position: 'right',
  offset: [10, 0],
  fontSize: 18,
};
  mycharts.setOption({
    //组件标题
    title: {
    text: ''
  },
  legend: {
    // data: ['2015', '2016']
  },
  tooltip: {
    trigger: 'axis',
    axisPointer: {
      type: 'shadow'
    }
  },
  grid: {
    containLabel: true,
    left: 20
  },
  yAxis: {
    data: [...reviewStates],
    inverse: true,
    axisLine: { show: false },
    axisTick: { show: false },
    axisLabel: {
      margin: 30,
      fontSize: 18
    },
    axisPointer: {
      label: {
        show: true,
        margin: 30
      }
    },
  
  },
  xAxis: {
    splitLine: { show: false },
    axisLabel: { show: false },
    axisTick: { show: false },
    axisLine: { show: false },
    // interval:1
  },
  series: [
    {
      // name: '2015',
      type: 'bar',
      label: labelSetting,
      barCategoryGap: '50%',
      
      data: reviewStates.map(status => inspection.findings.filter(item => item.status === status).length)
    },
    
  ]
  });
})


</script>

<style scoped lang="scss">
.box1 {
  width: 100%;
  height: 100%;
  background: url(../../images/dataScreen-main-cb.png) no-repeat;
  background-size: 100% 100%;
  margin: 20px 0px;

  .title {
    margin-left: 20px;
    margin-top: 15px;

    p {
      color: white;
      font-size: 20px;
    }
  }

  .sex {
    display: flex;
    justify-content: center;

    .man {
      margin: 20px;
      width: 111px;
      height: 115px;
      // background: url(../../images/man-bg.png) no-repeat;
      display: flex;
      justify-content: center;
      align-items: center;

      img {
        width: 80px;
        height: 80px;
      }
    }

    .women {
      margin: 20px;
      width: 111px;
      height: 115px;
      background: url(../../images/woman-bg.png) no-repeat;
      display: flex;
      justify-content: center;
      align-items: center;
    }

  }

  .rate {
    display: flex;
    justify-content: space-between;
    color: white;
  }

  .charts {
    height: 100px;
  }
}
</style>
