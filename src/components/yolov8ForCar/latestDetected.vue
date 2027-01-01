<script setup>
import axios from 'axios';
import { onMounted, ref, onUnmounted } from 'vue';
import useVehicleNumStore from '@/store/detected/vehicleNum';
const vehicleNumStore = useVehicleNumStore();
const result = ref(null);
const latestDetectedData = ref({ car: 0, van: 0, bus: 0, truck: 0 });

// 定义更新识别检测数据的函数
const fetchData = async () => {
  try {
    const response = await axios.get('http://127.0.0.1:5001/test');
    result.value = response.data;
    if (result.value && result.value.latest_vehicle_counts) {
      latestDetectedData.value = result.value.latest_vehicle_counts;
      vehicleNumStore.latestCar = latestDetectedData.value.car;
      vehicleNumStore.latestVan = latestDetectedData.value.van;
      vehicleNumStore.latestBus = latestDetectedData.value.bus;
      vehicleNumStore.latestTruck = latestDetectedData.value.truck;
      vehicleNumStore.setLatestNumToLocal()
    } else {
      console.error('返回的数据格式不符合预期:', result.value);
    }
  } catch (error) {
    console.error('请求失败:', error);
  }
};

let intervalId;
onMounted(() => {
  fetchData();
  intervalId = setInterval(fetchData, 1000); 
});

// 在组件卸载时清除定时任务
onUnmounted(() => {
  clearInterval(intervalId);
});
</script>

<template>
  <div>
    <div style="font-weight: bold;">
      最新检测数据 - 汽车数：{{ latestDetectedData.car }}辆,
      面包车数：{{ latestDetectedData.van }}辆,
      公交车数：{{ latestDetectedData.bus }}辆,
      卡车数：{{ latestDetectedData.truck }}辆
    </div>
  </div>
</template>

<style scoped>
</style>