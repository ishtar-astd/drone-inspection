<script setup>
import { ref, onMounted,watch } from 'vue'
import { BorderBox10 } from '@kjgl77/datav-vue3';
import noData from '@/assets/nodata.png'
import { nextTick } from 'vue';
import vr1  from '@/views/planeRoute/Management/Line/dock2/virtualDroneControl.vue'
import vr2  from '@/views/planeRoute/Management/Line/dock2/virtualControlEdit.vue'
const isTakeOff = ref(false)
const takeOff = () => {
  isTakeOff.value = true
}
const images = ref([
//   { src: '/mock/images/01.png' },
//   { src: '/mock/images/02.png' },
//   { src: '/mock/images/03.png' },
])
// 存储无人机拍摄的照片数量
const imgCount = ref(0)
imgCount.value = images.value.length    
watch(images, (newVal) => {
  imgCount.value = newVal.length
})
// ts
import axios from 'axios'

// 获取 CSRF Token
let csrfToken = null
async function fetchCsrfToken() {
  try {
    const response = await axios.get('/api/csrf/')
    csrfToken = response.data.csrfToken
    console.log("imglist已获取token")
    // await getKeyframeImages()
  } catch (error) {
    console.error("Error fetching CSRF token:", error.response?.data || error.message)
  }
}
// 测试
async function test() {
  try {
    const response = await axios.get(
        'http://127.0.0.1:8004/test/',
      {},
      {
        headers: {
          'X-CSRFToken': csrfToken,
          'Content-Type': 'application/json',
        },
        withCredentials: true,
      }
    )
    console.log("response:",response)
    console.log("response.data:",response.data)
    console.log("response.data.data:",response.data.data)
    console.log("response.data.data.map:",response.data.data.map)
    if (response.data.status === 'success') {
    images.value = response.data.data.map(img => ({ src: img.data }))
      await nextTick(); // 确保 DOM 更新完成
    } else {
        console.log("imglist请求图片字符失败")
      throw new Error('请求失败')
    }

  } catch (err) {
    console.log('获取关键帧失败:加载图片失败')
  } 
//   finally {
//     loading.value = false
//   }
}
// 获取关键帧图片


onMounted(async () => {
  await fetchCsrfToken()
  await test()
//   await getKeyframeImages()
})

</script>
<template>
<!-- <div class="imgList"> -->
<BorderBox10 style="position: absolute;bottom: 7px;left: 270px;font-family: 'Arial', sans-serif;background-color: rgba(49, 68, 83, 0.8);max-width: 850px;width: 820px;height: 228px;border-radius: 5px;box-shadow: 0 4px 8px rgba(0, 0, 0, 0.1);overflow: hidden;padding: 5px;z-index: 9;">
  <div style="color: white;margin-left: 20px;margin-top: 5px;">无人机巡检照片获取（{{imgCount}}）张</div>
  <div class="imgs" v-if="images.length">
    <div class="img" v-for="(image, index) in images" :key="index">
        <img :src="image.src" alt="Image" style="width: 100%; height: auto;" />
    </div>
  </div>
  <div class="imgs" v-else>
    <div class="img">
        <img :src= noData alt="Image" style="width: 100%; height: auto;" />
    </div>
  </div>
  <div v-if="!isTakeOff">
    <vr2 @take-Off="takeOff"></vr2>
  </div>
  <div v-else>
    <vr1></vr1>
  </div>
</BorderBox10>
<!-- </div>   -->
</template>
<style scoped>
.imgList {
    position: absolute;
    bottom: 0px;
    left: 10px;
    font-family: 'Arial', sans-serif;
    background-color: rgba(49, 68, 83, 0.8);
    max-width: 850px;
    height: 228px;
    border-radius: 5px;
    box-shadow: 0 4px 8px rgba(0, 0, 0, 0.1);
    overflow: hidden;
    z-index: 9;
}
.imgs{
    display: flex;
    margin-left: 15px;
    min-width: 100%;
    overflow-x: auto;
}
.img{
    width: 270px;
    height: 185px;
    background-color: rgba(255, 255, 255, 0.5);
    border-radius: 5px;
    margin: 5px;
    padding: 5px;
    overflow: hidden;
    flex-shrink: 0; /* 防止图片被压缩 */
}
.el-button {
    width: 100%;
    margin: 5px 0;
}

.el-select {
    width: 100%;
}

.el-option {
    text-align: left;
}

.el-radio-button {
    margin: 3px 0;
}

.el-radio-button__inner {
    border-radius: 4px;
}

.el-radio-button__orig-radio:checked + .el-radio-button__inner {
    box-shadow: 0 2px 4px rgba(0, 0, 0, 0.2);
}

.el-radio-button:first-child .el-radio-button__inner {
    border-radius: 4px 4px 0 0;
}

.el-radio-button:last-child .el-radio-button__inner {
    border-radius: 0 0 4px 4px;
}

.el-radio-button__inner::after {
    content: '';
    position: absolute;
    top: 50%;
    left: 0;
    width: 100%;
    height: 2px;
    background-color: #fff;
    transform: translateY(-50%);
}

.el-radio-button:first-child .el-radio-button__inner::after {
    display: none;
}

.el-radio-button__inner:hover {
    background-color: rgba(255, 255, 255, 0.9);
}

.el-radio-button__orig-radio:disabled + .el-radio-button__inner {
    background-color: rgba(255, 255, 255, 0.5);
    color: #ccc;
}

.el-radio-button__orig-radio:disabled + .el-radio-button__inner:hover {
    background-color: rgba(255, 255, 255, 0.5);
}

.el-radio-button__inner {
    padding: 5px 10px;
    border: none;
}

.el-radio-button:first-child .el-radio-button__inner {
    border-top: none;
}

.el-radio-button:last-child .el-radio-button__inner {
    border-bottom: none;
}

.el-radio-button__inner {
    border: 1px solid #dcdfe6;
}

.el-radio-button__inner:hover {
    border-color: #409eff;
}
</style>
