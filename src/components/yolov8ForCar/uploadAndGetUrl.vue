<script setup>
import { getImageUrl,uploadImage,uploadData } from '@/api/detected/detectedAPI'
import { ElMessage } from 'element-plus';
const baseUrl = "C:/Users/wyk31/Desktop/mockData/检测结果/" 
const handleFileChange = (event) => {
  const fileName = event.target.files[0];
  const fileUrl = baseUrl+ fileName.name
  uploadData.image_path = fileUrl
  uploadImage(uploadData).then(res => {
    console.log(res)
    ElMessage.success('上传成功')
  }).catch(err => {
    console.log(err)
  })
  getImageUrl('cloud','detected/'+fileName.name).then(res => {
    console.log(res.url)
    ElMessage.success('获取外链成功')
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