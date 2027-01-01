<script setup lang="ts">
import { ref, onMounted } from 'vue';
import * as echarts from 'echarts/core';
import { TooltipComponent } from 'echarts/components';
import { GaugeChart } from 'echarts/charts';
import { CanvasRenderer } from 'echarts/renderers';

echarts.use([TooltipComponent, GaugeChart, CanvasRenderer]);
var chartRef = ref(null);
var myChart = null;
var option 
onMounted(() => {
    if (chartRef.value !== null) {
        myChart = echarts.init(chartRef.value);
        option = {
            tooltip: {
                formatter: '{a} <br/>{b} : {c}%'
            },
            series: [
                {
                    name: 'Pressure',
                    type: 'gauge',
                    progress: {
                        show: true
                    },
                    detail: {
                        valueAnimation: true,
                        formatter: '{value}'
                    },
                    data: [
                        {
                            value: 50,
                            name: 'SCORE'
                        }
                    ],
                    axisLabel: {
                        color: '#cdf7f3s', // 设置刻度标签的颜色
                        fontSize: 10 // 设置刻度标签的字体大小
                    },
                }
            ]
        };
        myChart.setOption(option);
    }
})

</script>
<template>
    <div ref="chartRef" style="width: 240px;height: 240px;"></div>
</template>
<style scoped></style>
