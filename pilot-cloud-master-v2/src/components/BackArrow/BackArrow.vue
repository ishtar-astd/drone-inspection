<template>
  <div class="back"><el-icon>
      <HomeFilled />
    </el-icon>
    <span @click="goBack()">返回首页</span>
  </div>
</template>
<script lang="ts" setup>
import { HomeFilled } from '@element-plus/icons-vue'
import { useRouter } from 'vue-router'
const router = useRouter()
const goBack = () => {
  router.push('/')
}
</script>
<style scoped>
.back {
  position: fixed;
  top: 10px;
  left: 10px;
  cursor: pointer;
  z-index: 1000; /* 确保它在地图容器之上 */
  background-color: rgba(255, 255, 255, 0.7); /* 半透明背景 */
  padding: 10px;
  border-radius: 5px;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.2);
}
</style>