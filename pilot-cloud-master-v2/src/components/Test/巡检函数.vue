<template>
  <div class="uav-line-create">
    <h1>UAV Line Create</h1>
    <p>Generated Route Array:</p>
    <pre>{{ processedRouteArray }}</pre>
  </div>
</template>

<script setup>
import { ref } from 'vue';
// 假设 uavLineCreate 和 calLineRate 函数在 utils.js 文件中
import {uavLineCreate,processRouteArray} from '@/utils/traffic/uavLineCreate';

const routeArray = ref([]);
const processedRouteArray = ref([]);
// Mock 参数
const lineWidth = 6; // 道路宽度大于5m
const coordsArrayofLeft = [
  [115.823215, 28.715878],
  [115.824215, 28.716878],
  [115.825215, 28.717878],
];
const coordsArrayofRight = [
  [115.823218, 28.715880],
  [115.824218, 28.716880],
  [115.825218, 28.717880],
];

// 调用函数生成航线
routeArray.value = uavLineCreate(lineWidth, coordsArrayofLeft, coordsArrayofRight);

// 处理航线数组并更新 processedRouteArray
if (Array.isArray(routeArray.value)) {
  processedRouteArray.value = processRouteArray(6,routeArray.value.flat());
} else {
  console.error('uavLineCreate 函数返回的不是一个数组');
}
</script>

<style scoped>
.uav-line-create {
  padding: 20px;
  background-color: #f7f7f7;
  border-radius: 8px;
  max-width: 600px;
  margin: 20px auto;
  font-family: Arial, sans-serif;
}
pre {
  background-color: #eee;
  border: 1px solid #ddd;
  padding: 10px;
  border-radius: 4px;
}
</style>