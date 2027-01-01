<script setup>
import { ref } from 'vue'
import { ElMessage } from 'element-plus'
import { Minio } from 'minio-js'
import { ipConfig } from '@/types/ip_sn'
import { insertHistory } from '@/api/postgresql/historyAPI'
import { importRoute } from '@/views/AreaLineManager/routeFile'

const picker = ref()
const busy = ref(false)
async function handleFiles(event) {
  const file = event.target.files?.[0]
  event.target.value = ''
  if (!file || busy.value) return
  if (!/\.kmz$/i.test(file.name)) return ElMessage.warning('仅支持上传 KMZ 文件')
  const accessKey = import.meta.env.LOCAL_MINIO_ACCESS_KEY
  const secretKey = import.meta.env.LOCAL_MINIO_SECRET_KEY
  if (!accessKey || !secretKey) return ElMessage.warning('尚未配置 MinIO，可使用历史航线管理导入文件')
  busy.value = true
  let uploaded = false
  try {
    const data = await importRoute(file)
    const client = new Minio.Client({ endPoint:ipConfig.ip, port:9000, useSSL:false, accessKey, secretKey })
    const path = 'historyWayline/' + file.name
    const bytes = window.Buffer.from(await file.arrayBuffer())
    await new Promise((resolve, reject) => {
      client.putObject('cloud', path, bytes, err => err ? reject(err) : resolve())
    })
    uploaded = true
    const result = await insertHistory({ ...data, path, name:file.name.slice(0,-4), description:null })
    if (result !== 1) throw new Error()
    ElMessage.success('已上传至 MinIO 并保存航线')
  } catch {
    ElMessage.error(uploaded ? '文件已上传，但历史航线保存失败' : '上传失败，请检查 KMZ 文件和 MinIO 连接')
  } finally {
    busy.value = false
  }
}
</script>

<template>
  <div>
    <button class="lBut" type="button" :disabled="busy" @click="picker?.click()">{{ busy ? '上传中…' : '上传至 MinIO' }}</button>
    <input ref="picker" type="file" accept=".kmz" hidden @change="handleFiles"/>
  </div>
</template>

<style scoped>
.lBut {
  width: 115px;
  height: 32px;
  font-size: 15px;
  line-height: 1.15;
  display: flex;
  justify-content: center;
  align-items: center;
  margin-left: 5px;
  border-radius: 4px;
  padding: 8px 10px;
  transition: all 0.5s;
  white-space: nowrap;
  background-color: #409eff;
  color: white;
  border: 1px solid #409eff;
  cursor: pointer;
}
.lBut:hover {
  background-color: #66b1ff;
  border-color: #66b1ff;
}
</style>