<template>
    <div class="box">
        <div class="top">
            <p class="title">疑似违章建筑统计</p>
            <p class="bg"></p>
            <p class="right">待核查<span>{{ inspection.pendingCount }}</span>条</p>
        </div>
        <div class="number">
            <span v-for="(item, index) in people" :key="index">{{ item }}</span>
        </div>
        <!-- 盒子将来echarts展示图形图标的节点 -->
        <div class="charts" ref="charts"></div>
    </div>
</template>

<script setup lang="ts">
import { useBuildingInspection } from '@/store/buildingInspection'
const inspection = useBuildingInspection()
import * as echarts from 'echarts';
// 水球图扩展插件
import 'echarts-liquidfill'

//格子人数
import { computed, ref, onMounted } from 'vue';
const people = computed(() => String(inspection.findings.length) + '条');


//获取节点
let charts = ref();
onMounted(() => {
    //获取echarts类的实例
    let mycharts = echarts.init(charts.value);
    //设置实例的配置项
    mycharts.setOption({
        //标题组件
        title: {
            text: '待核查比例'
        },
        //x|y轴组件
        xAxis: {},
        yAxis: {},
        //系列:决定你展示什么样的图形图标
        series: {
            type: 'liquidFill',//系列
            data: [inspection.pendingCount / Math.max(1, inspection.findings.length)],//展示的数据0.6一个浪，0.4一个狼60%、50%、40% 和 30% 的位置创建一个图表波浪。
            waveAnimation: true,//动画
            animationDuration: 3,//动画时间3秒
            animationDurationUpdate: 0,
            radius: '100%',//半径
            outline: {//外层边框颜色设置
                show: true,
                borderDistance: 8,
                itemStyle: {
                    color: 'skyblue',
                    borderColor: '#294D99',
                    borderWidth: 8,
                    shadowBlur: 20,
                    shadowColor: 'rgba(0, 0, 0, 0.25)'
                }
            },
        },
        //布局组件
        grid: {
            left: 0,
            right: 0,
            top: 0,
            bottom: 0
        }

    })
})
</script>

<style scoped lang="scss">
.box {
    background: url(../../images/dataScreen-main-lb.png) no-repeat;
    background-size: 100% 100%;
    margin-top: 10px;

    .top {
        margin-left: 20px;

        .title {
            color: white;
            font-size: 20px;
            margin-top: 24px;

        }

        .bg {
            width: 68px;
            height: 7px;
            background: url(../../images/dataScreen-title.png) no-repeat;
            // 背景图盒子一样大
            background-size: 100% 100%;
            margin-top: 10px;
        }

        .right {
            // 飘到右边
            float: right;
            color: white;
            font-size: 20px;

            span {
                color: yellowgreen;
            }
        }
    }

    .number {
        padding: 10px;
        margin-top: 30px;
        display: flex;


        span {
            margin-top: 20px;
            // 每个span占份数是一份
            flex: 1;

            height: 40px;
            //文字居中
            text-align: center;
            line-height: 40px;
            background: url(../../images/total.png) no-repeat;
            background-size: 100% 100%;
            color: #29fcff;
        }
    }

    .charts {
        width: 100%;
        height: 270px;
    }
}
</style>