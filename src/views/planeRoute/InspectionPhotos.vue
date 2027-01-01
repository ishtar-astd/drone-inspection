<script setup lang="ts">
import { ref } from 'vue'
import { ElMessage } from 'element-plus'
import { photos } from './inspectionSession'
const emit = defineEmits(['pick'])
const input = ref<HTMLInputElement>()
function choose() {
  emit('pick')
  input.value?.click()
}
function select() {
  if (!input.value) return
  const files = Array.from(input.value.files ?? []).filter(f =>
    /\.(jpe?g|png|webp)$/i.test(f.name) && f.size && f.size <= 32 * 1024 * 1024)
  input.value.value = ''
  if (!files.length) return ElMessage.warning('请选择不超过 32 MB 的 JPG、PNG 或 WebP 照片')
  photos.value = files
  ElMessage.success('已选择 ' + files.length + ' 张巡检照片')
}
</script>
<template>
  <input ref="input" hidden type="file" accept=".jpg,.jpeg,.png,.webp" multiple @change="select"/>
  <el-button type="primary" class="inspection-photo" :title="photos.map(f => f.name).join('、') || '巡检视频页可切换至照片检测'" @click="choose">
    {{ photos.length ? '照片 ' + photos.length + ' 张' : '选择照片' }}
  </el-button>
</template>
