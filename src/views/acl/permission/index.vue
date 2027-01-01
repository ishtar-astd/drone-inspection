<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { ElMessage } from 'element-plus'
import { Refresh } from '@element-plus/icons-vue'
import { ELocalStorageKey } from '@/types/enums'
import { getMediaFiles, downloadMediaFile } from '@/api/media'
import ManagementList from '../ManagementList.vue'

interface Capture {
  file_id: string
  file_name: string
  file_path: string
  drone: string
  payload: string
  is_original: boolean
  create_time: string
}
const rows = ref<Capture[]>([])
const keyword = ref('')
const source = ref('')
const loading = ref(false)
const error = ref('')
const downloading = ref('')
const page = ref(1)
const total = ref(0)
const pageSize = 20
const filtered = computed(() => rows.value.filter(row =>
  (!source.value || String(row.is_original) === source.value) &&
  [row.file_name, row.file_path, row.drone, row.payload].some(value => value?.toLowerCase().includes(keyword.value.trim().toLowerCase()))
))
function workspace() {
  return localStorage.getItem(ELocalStorageKey.WorkspaceId)
}
async function load(to = page.value) {
  const id = workspace()
  if (!id) {
    error.value = '尚未获取工作空间，请登录平台后重新加载。'
    return
  }
  error.value = ''
  loading.value = true
  try {
    const res = await getMediaFiles(id, { page:to, page_size:pageSize, total:total.value })
    if (res.code !== 0 || !Array.isArray(res.data?.list)) throw new Error()
    rows.value = res.data.list
    total.value = res.data.pagination.total
    page.value = to
  } catch {
    error.value = '拍摄记录加载失败，请检查登录状态及媒体接口。'
  } finally { loading.value = false }
}
async function download(row: Capture) {
  const id = workspace()
  if (!id || downloading.value) return
  downloading.value = row.file_id
  try {
    const blob = await downloadMediaFile(id, row.file_id)
    if (!blob?.size) throw new Error()
    const link = document.createElement('a')
    link.download = row.file_name
    link.href = URL.createObjectURL(blob)
    link.click()
    setTimeout(() => URL.revokeObjectURL(link.href), 3000)
  } catch { ElMessage.error('下载失败，请检查文件存储服务') }
  finally { downloading.value = '' }
}
onMounted(load)
</script>

<template>
  <ManagementList v-model:search="keyword" title="拍摄管理" heading="拍摄文件"
    :subtitle="'当前工作空间 · 共 '+total+' 个文件'" :placeholder="(total>pageSize?'本页':'')+'文件名、路径、设备或相机'"
    :loading="loading" :error="error" @retry="load()" :visible="filtered.length" :total="total">
    <template #filters>
      <select class="command-field" v-model="source" aria-label="筛选原图">
        <option value="">全部文件</option><option value="true">原图</option><option value="false">非原图</option>
      </select>
      <el-button :icon="Refresh" :disabled="loading" @click="load()">刷新</el-button>
    </template>
    <el-table :data="filtered" row-key="file_id" :empty-text="rows.length ? '没有匹配的文件' : '当前工作空间暂无拍摄文件'">
      <el-table-column label="文件名" prop="file_name" min-width="180" show-overflow-tooltip/>
      <el-table-column label="文件路径" prop="file_path" min-width="200" show-overflow-tooltip/>
      <el-table-column label="格式" width="93">
        <template #default="{row}">{{ row.file_name?.includes('.') ? row.file_name.split('.').pop().toUpperCase() : '—' }}</template>
      </el-table-column>
      <el-table-column label="设备" prop="drone" min-width="134" show-overflow-tooltip/>
      <el-table-column label="相机" prop="payload" min-width="120" show-overflow-tooltip/>
      <el-table-column label="是否原图" width="110">
        <template #default="{row}"><span class="command-status" :class="{original:row.is_original}">
          {{ row.is_original == null ? '—' : row.is_original ? '是' : '否' }}
        </span></template>
      </el-table-column>
      <el-table-column label="创建时间" min-width="190">
        <template #default="{row}">{{ row.create_time?.replace('T',' ') || '—' }}</template>
      </el-table-column>
      <el-table-column label="操作" fixed="right" width="92">
        <template #default="{row}">
          <el-button link type="primary" :loading="downloading === row.file_id" @click="download(row)">下载</el-button>
        </template>
      </el-table-column>
    </el-table>
    <template #pagination>
      <el-pagination v-if="total>pageSize" layout="prev,pager,next" :pager-count="5"
        :current-page="page" :total="total" :page-size="pageSize" @current-change="load"/>
    </template>
  </ManagementList>
</template>

<style scoped>
.original { color:var(--command-accent); background:var(--command-accent-soft); }
</style>
