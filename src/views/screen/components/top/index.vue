<template>
    <div>
        <div class="top">
            <div class="left">
                <span class="lbtn" @click="goHome()">首页</span>
            </div>
            <div class="center">
                <div class="title">智安慧翼平台数据可视化大屏</div>
            </div>
            <div class="right">
                <span class="rbtn" @click="staticInfo()">统计简报</span>
                <span class="time">当前时间:{{ time }}</span>
            </div>
        </div>
    </div>

</template>

<script setup lang="ts">

//点击首页按钮回到首页
import { useRouter } from 'vue-router';

import { ref, onMounted, onBeforeUnmount } from 'vue';

import moment from 'moment';
//存储当前时间
let time = ref(moment().format('YYYY年MM月DD日 hh:mm:ss'));
let timer = ref(0);

//获取路由器对象
let $router = useRouter();
//按钮的点击回调
const goHome = () => {
    $router.push('/home')
}
// 跳转到统计报告页面
const staticInfo = () => {
    $router.push('/report')
}
</script>
<style scoped lang="scss">
.top {
    width: 100%;
    height: 40px;
    display: flex;

    .left {
        flex: 1.5;
        background: url(../../images/dataScreen-header-left-bg.png) no-repeat;
        background-size: cover;

        .lbtn {
            width: 150px;
            height: 40px;

            // 浮动float
            float: right;
            background: url(../../images/dataScreen-header-btn-bg-l.png) no-repeat;
            background-size: 100% 100%;

            //文本居中text-align
            text-align: center;
            line-height: 40px;
            color: #29fcff;
            font-size: 20px;
        }
    }

    .center {
        flex: 2;

        // 标题
        .title {
            width: 100%;
            height: 74px;
            background: url(../../images/dataScreen-header-center-bg.png)no-repeat;
            background-size: 100% 100%;
            text-align: center;
            line-height: 74px;
            color: #29fcff;
            font-size: 30px;
        }
    }

    .right {
        flex: 1.5;
        background: url(../../images/dataScreen-header-left-bg.png) no-repeat;
        background-size: cover;
        display: flex;
        justify-content: space-between;
        align-items: center;

        .rbtn {

            width: 150px;
            height: 40px;
            background: url(../../images/dataScreen-header-btn-bg-r.png) no-repeat;
            background-size: 100% 100%;
            text-align: center;
            line-height: 40px;
            color: #29fcff;
        }

        .time {
            color: #29fcff;
            font-size: 20px;
        }


    }
}
</style>
