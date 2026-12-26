<script setup>
import axios from 'axios';
import { ref } from 'vue';
import { ElMessage } from 'element-plus';
import { ipConfig } from '@/types/ip_sn';
const WPML = ref(null);

const GetWPML = async() => {
  try {
    await axios.get(`http://${ipConfig.ip}:6789/autoWpml`,{
		headers: {
			'x-auth-token': (localStorage.getItem('x-auth-token') || ''),
		},
	}).then((res) => {
		WPML.value = res.data;
    });
  } catch (error) {
    // 处理错误情况，例如打印错误信息或显示提示
    console.error('Error fetching data:', error);
    ElMessage.error('Failed to fetch data');
  }
}
</script>

<template>
<div>
  <el-button @click="GetWPML">
    GetWPML
  </el-button>
</div>
</template>

<style scoped>
</style>