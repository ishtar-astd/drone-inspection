<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { ArrowLeft, FolderOpened, Refresh } from '@element-plus/icons-vue'
import axios from 'axios'
import ManagementList from '../ManagementList.vue'

interface Entry {
  name: string
  original_count?: number
  recognized_count?: number
  image_count?: number
  count?: number
  url?: string
}
const api = '/api/api4'
const path = ref<string[]>([])
const depth = computed(() => path.value.length)
const headings = ['日期列表', '时间区间', '文件类别', '文件列表']
const names = ['日期', '时间范围', '类别', '文件名']
const keyword = ref('')
const rows = ref<Entry[]>([])
const filtered = computed(() => rows.value.filter(row => row.name.toLowerCase().includes(keyword.value.trim().toLowerCase())))
const loading = ref(false)
const error = ref('')
const total = ref(0)
const pages = ref([1,1,1,1])
const size = ref(10)
const page = computed(() => pages.value[depth.value])
const dirs = computed(() => path.value.map(encodeURIComponent).join('/'))
let sequence = 0

async function load() {
  const id = ++sequence
  loading.value = true
  error.value = ''
  rows.value = []
  try {
    const params = { page:page.value, page_size:size.value }
    if (depth.value === 2) {
      const categories = await Promise.all(['原视频', '识别视频', '关键帧图片'].map(async name => {
        const {data} = await axios.get(api+'/files/'+dirs.value+'/'+encodeURIComponent(name)+'/count/')
        return { name, count:data.count }
      }))
      if (id !== sequence) return
      rows.value = categories
      total.value = categories.length
    } else {
      const endpoint = depth.value === 0 ? 'date-folders/' : (depth.value === 1 ? 'time-folders/' : 'files/')+dirs.value+'/'
      const {data} = await axios.get(api+'/'+endpoint, {params})
      if (id !== sequence) return
      if (!Array.isArray(data.data)) throw new Error()
      rows.value = data.data.map((item: Entry & {date?:string, time_range?:string}) => ({
        ...item, name:item.date ?? item.time_range ?? item.name
      }))
      total.value = data.total
    }
  } catch {
    if (id === sequence) error.value = '无法加载'+headings[depth.value]+'，请检查本机媒体服务。'
  } finally {
    if (id === sequence) loading.value = false
  }
}

function navigate(row?: Entry) {
  if (row) {
    if (depth.value === 3 || row.count === 0) return
    path.value.push(row.name)
    pages.value[depth.value] = 1
  } else path.value.pop()
  keyword.value = ''
  load()
}
function turn(to: number) {
  pages.value[depth.value] = to
  keyword.value = ''
  load()
}
async function remove(row: Entry) {
  try {
    await ElMessageBox.confirm('确定删除文件“'+row.name+'”？', '删除媒体文件', {
      customClass:'command-dialog', confirmButtonText:'删除', cancelButtonText:'取消',
      confirmButtonClass:'el-button--danger', type:'warning'
    })
  } catch { return }
  try {
    await axios.delete(api+'/delete-file/'+dirs.value+'/'+encodeURIComponent(row.name)+'/')
    ElMessage.success('文件已删除')
    if (rows.value.length === 1 && page.value > 1) pages.value[depth.value]--
    load()
  } catch { ElMessage.error('删除失败，请检查文件及媒体服务') }
}
onMounted(load)
</script>

<template>
  <ManagementList v-model:search="keyword" title="媒体管理" :heading="headings[depth]"
    :subtitle="path.length ? path.join(' / ') : '按拍摄日期查看原视频、识别视频和关键帧图片'"
    :placeholder="(total > size ? '搜索本页' : '搜索') + names[depth]" :loading="loading"
    :error="error" @retry="load" :visible="filtered.length" :total="total">
    <template #filters>
      <el-button v-if="depth" :icon="ArrowLeft" @click="navigate()">返回上级</el-button>
      <el-button :icon="Refresh" :disabled="loading" @click="load">刷新</el-button>
    </template>
    <el-table :key="depth" :data="filtered" row-key="name" :empty-text="keyword ? '没有匹配的记录' : '暂无媒体记录'"
      :class="{folders:depth<3}" @row-click="navigate">
      <el-table-column :label="names[depth]" min-width="170" show-overflow-tooltip>
        <template #default="{row}">
          <el-icon v-if="depth<3" class="folder"><FolderOpened/></el-icon>{{ row.name }}
        </template>
      </el-table-column>
      <template v-if="depth===1">
        <el-table-column prop="original_count" label="原视频" min-width="104"/>
        <el-table-column prop="recognized_count" label="识别视频" min-width="118"/>
        <el-table-column prop="image_count" label="关键帧图片" min-width="125"/>
      </template>
      <el-table-column v-if="depth===2" prop="count" label="文件数量" min-width="105"/>
      <el-table-column label="操作" fixed="right" :width="depth===3 ? 154 : 136">
        <template #default="{row}">
          <div v-if="depth===3" class="command-actions">
            <a v-if="row.url" :href="row.url" target="_blank" rel="noopener">{{ path[2]==='关键帧图片'?'查看':'播放' }}</a>
            <el-button link type="danger" @click.stop="remove(row)">删除</el-button>
          </div>
          <el-button v-else link type="primary" :disabled="row.count===0" @click.stop="navigate(row)">
            {{ ['查看时段','查看类别','查看文件'][depth] }}
          </el-button>
        </template>
      </el-table-column>
    </el-table>
    <template #pagination>
      <div v-if="total>10" class="command-actions">
        <select class="command-field" aria-label="每页条数" v-model.number="size" @change="pages=[1,1,1,1];turn(1)">
          <option v-for="n in [10,20,30]" :key="n" :value="n">{{ n }} 条/页</option>
        </select>
        <el-pagination layout="prev,pager,next" :pager-count="5" :current-page="page"
          :total="total" :page-size="size" @current-change="turn"/>
      </div>
    </template>
  </ManagementList>
</template>

<style scoped>
.folders :deep(tbody tr) { cursor:pointer; }
.folder { vertical-align:-2px; margin-right:10px; font-size:16px; }
.folder, a { color:var(--command-accent); }
</style>
