<script setup>
import axios from 'axios';
import { onMounted, ref, onUnmounted } from 'vue';
import useVehicleNumStore from '@/store/detected/vehicleNum';
const vehicleNumStore = useVehicleNumStore();
const result = ref(null);
const totalDetectedData = ref({ car: 0, van: 0, bus: 0, truck: 0 });

// 定义更新识别检测数据的函数
const fetchData = async () => {
  try {
    const response = await axios.get('http://127.0.0.1:5001/test');
    result.value = response.data;
    if (result.value && result.value.total_vehicle_counts) {
      totalDetectedData.value = result.value.total_vehicle_counts;
      vehicleNumStore.totalCar = totalDetectedData.value.car;
      vehicleNumStore.totalVan = totalDetectedData.value.van;
      vehicleNumStore.totalBus = totalDetectedData.value.bus;
      vehicleNumStore.totalTruck = totalDetectedData.value.truck;
      vehicleNumStore.setTotalNumToLocal()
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
      累计检测数据 - 汽车数：{{ totalDetectedData.car }}辆,
      面包车数：{{ totalDetectedData.van }}辆,
      公交车数：{{ totalDetectedData.bus }}辆,
      卡车数：{{ totalDetectedData.truck }}辆
    </div>
  </div>
</template>

<style scoped>
</style>