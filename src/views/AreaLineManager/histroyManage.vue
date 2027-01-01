<script setup lang="ts">
import ThemeDrawing from '@/components/ThemeDrawing.vue'
import { computed, onMounted, ref } from 'vue'
import { useMediaQuery } from '@vueuse/core'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { FolderOpened, Plus, Refresh, Search, Upload, Position } from '@element-plus/icons-vue'
import { deleteHistoryById, getHistoryById, getHistoryList, type HistoryRoute } from '@/api/postgresql/historyAPI'
import RouteDialog from './RouteDialog.vue'
import { downloadKml, downloadRoute, extractPoints, routePoints, unpackKml, type Position as LonLat } from './routeFile'

const router = useRouter()
const wide = useMediaQuery('(min-width: 640px)')
const dialog = ref<InstanceType<typeof RouteDialog>>()
const fileInput = ref<HTMLInputElement>()
const unzip = ref(false)
const routes = ref<HistoryRoute[]>([])
const loading = ref(false)
const failed = ref(false)
const filter = ref('')
const query = ref('')
const page = ref(1)
const pageSize = 10
const filtered = computed(() => routes.value.filter(row =>
  [row.name, row.description].some(value => (value || '').toLowerCase().includes(query.value))))
const current = computed(() => filtered.value.slice((page.value - 1) * pageSize, page.value * pageSize))

function search(value = filter.value) {
  filter.value = value
  query.value = value.trim().toLowerCase()
  page.value = 1
}

async function load() {
  loading.value = true
  failed.value = false
  try {
    routes.value = await getHistoryList()
    page.value = Math.min(page.value, Math.ceil(filtered.value.length / pageSize) || 1)
  } catch {
    failed.value = true
  } finally {
    loading.value = false
  }
}

async function remove(row: HistoryRoute) {
  try {
    await ElMessageBox.confirm('确定删除航线“' + row.name + '”及其历史记录？', '删除航线', {
      customClass: 'command-dialog', confirmButtonText: '删除', cancelButtonText: '取消',
      confirmButtonClass: 'el-button--danger', type: 'warning'
    })
  } catch { return }
  try {
    if (await deleteHistoryById(row.id) !== 1) throw new Error()
    ElMessage.success('航线已删除')
    await load()
  } catch {
    ElMessage.error('删除失败，请刷新列表后重试')
  }
}

function preview(points: LonLat[], name: string) {
  return router.push({ name: 'preview', state: { preview: JSON.stringify({ name, points }) } })
}

async function openFile(row: HistoryRoute, action: 'download' | 'preview') {
  try {
    const route = await getHistoryById(row.id)
    if (action === 'download') downloadRoute(route)
    else await preview(await routePoints(route), route.name)
  } catch (error) {
    ElMessage.error(error instanceof Error && !('isAxiosError' in error) ? error.message : '航线读取失败，请刷新后重试')
  }
}

function selectFile(extractOnly: boolean) {
  unzip.value = extractOnly
  const input = fileInput.value!
  input.accept = extractOnly ? '.kmz' : '.kml,.kmz'
  input.click()
}

async function readLocal(event: Event) {
  const input = event.target as HTMLInputElement
  const file = input.files?.[0]
  input.value = ''
  if (!file) return
  try {
    if (file.size > 16 * 1024 * 1024) throw new Error('请选择不超过 16 MB 的航线文件')
    const xml = unzip.value || /\.kmz$/i.test(file.name) ? await unpackKml(file, !unzip.value) : await file.text()
    if (unzip.value) downloadKml(xml, file.name)
    else await preview(extractPoints(xml), file.name)
  } catch (error) {
    ElMessage.error(error instanceof Error && /[\u4e00-\u9fff]/.test(error.message) ? error.message : '文件解析失败，请选择有效的 KML 或 KMZ 文件')
  }
}

onMounted(load)
</script>

<template>
  <section class="command-view management-view">
    <header class="command-page-heading">
      <ThemeDrawing/>
      <div><h1>历史航线管理</h1><p>共 {{ routes.length }} 条航线</p></div>
      <div class="command-actions">
        <input ref="fileInput" type="file" hidden @change="readLocal"/>
        <el-button :icon="FolderOpened" @click="selectFile(true)">解压 KMZ</el-button>
        <el-button :icon="Upload" @click="selectFile(false)">提取航点并预览</el-button>
        <el-button type="primary" :icon="Plus" @click="dialog?.open()">新增航线</el-button>
      </div>
    </header>
    <section class="command-panel">
      <header class="command-panel-heading">
        <h2>航线列表</h2>
        <form class="command-actions" @submit.prevent="search()">
          <input class="command-field" type="search" v-model="filter" placeholder="航线名称或描述" aria-label="搜索航线" @search="search()"/>
          <el-button :icon="Search" native-type="submit">搜索</el-button>
          <el-button :icon="Refresh" @click="search('')">重置</el-button>
        </form>
      </header>
      <div v-if="failed" class="management-empty" role="alert">
        <strong>暂时无法加载航线</strong><p>请检查航线服务和数据库连接。</p>
        <el-button @click="load">重新加载</el-button>
      </div>
      <el-table v-else v-loading="loading" :data="current" row-key="id">
        <el-table-column label="编号" prop="id" width="76"/>
        <el-table-column label="航线名称" prop="name" min-width="155" show-overflow-tooltip/>
        <el-table-column label="航线数据" min-width="155" show-overflow-tooltip>
          <template #default="{ row }">{{ row.path?.split(/[\\/]/).pop() || row.name + '.' + row.lineType }}</template>
        </el-table-column>
        <el-table-column label="类型" width="90">
          <template #default="{ row }"><span class="command-status">{{ row.lineType?.toUpperCase() || '未知' }}</span></template>
        </el-table-column>
        <el-table-column label="描述" min-width="160" show-overflow-tooltip>
          <template #default="{ row }">{{ row.description || '—' }}</template>
        </el-table-column>
        <el-table-column label="创建时间" width="186">
          <template #default="{ row }">{{ row.createTime ? new Date(row.createTime).toLocaleString('zh-CN', {hour12:false}) : '—' }}</template>
        </el-table-column>
        <el-table-column label="操作" :fixed="wide ? 'right' : false" width="206">
          <template #default="{ row }">
            <div class="command-actions">
              <el-button link type="primary" @click="openFile(row,'preview')">预览</el-button>
              <el-button link @click="dialog?.open(row)">编辑</el-button>
              <el-button link @click="openFile(row,'download')">下载</el-button>
              <el-button link type="danger" @click="remove(row)">删除</el-button>
            </div>
          </template>
        </el-table-column>
        <template #empty>
          <div class="management-empty">
            <el-icon><Position/></el-icon>
            <strong>{{ query ? '没有匹配的航线' : '暂无历史航线' }}</strong>
            <p>{{ query ? '换个名称或描述试试。' : '可导入 KML、KMZ 文件，或在二维航线规划中保存航线。' }}</p>
            <el-button v-if="query" link type="primary" @click="search('')">清除搜索</el-button>
            <RouterLink v-else to="/planeRoute/editLine">打开二维航线规划 →</RouterLink>
          </div>
        </template>
      </el-table>
      <footer v-if="!failed" class="management-footer">
        <span>显示 {{ current.length }} 条，共 {{ filtered.length }} 条</span>
        <el-pagination v-model:current-page="page" :total="filtered.length" :page-size="pageSize"
          hide-on-single-page layout="prev, pager, next" :pager-count="5" />
      </footer>
    </section>
    <RouteDialog ref="dialog" @saved="search(''); load()"/>
  </section>
</template>
