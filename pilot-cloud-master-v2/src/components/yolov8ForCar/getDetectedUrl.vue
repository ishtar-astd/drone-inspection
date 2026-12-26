<script setup>
import { getImageUrl } from '@/api/detected/detectedAPI'
import { ElMessage } from 'element-plus';
const handleFileChange = (event) => {
  const fileName = event.target.files[0];
  getImageUrl('cloud','detected/'+fileName.name).then(res => {
    console.log(res.url)
    ElMessage.success('获取外链成功')
    window.open(res.url, '_blank');
  }).catch(err => {
    console.log(err)
  })
};
</script>

<template>
  <div>
    <input type="file" @change="handleFileChange" />
  </div>
</template>

<style scoped >

</style>