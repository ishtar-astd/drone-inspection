<script setup>
import { getImageUrl,uploadImage,uploadData } from '@/api/detected/detectedAPI'
import { ElMessage } from 'element-plus';
import { ref } from 'vue';
const baseUrl = "C:/Users/wyk31/Desktop/mockData/检测结果/" 
const showUrl = ref('')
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
    showUrl.value = res.url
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
    <img :src = "showUrl"  alt="等待图片加载" v-if="showUrl" />
    <p v-else>等待图片加载...</p>
  </div>
</template>

<style scoped >
img{
  width: 100px;
}
</style>