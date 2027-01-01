<script setup lang="ts">
import { ref } from 'vue'
import { ElMessage } from 'element-plus'
import { getHistoryById, insertHistory, updateHistory, type HistoryRoute } from '@/api/postgresql/historyAPI'
import { importRoute, type RouteFile } from './routeFile'

const emit = defineEmits(['saved'])
const visible = ref(false)
const editing = ref<HistoryRoute>()
const drawing = ref<RouteFile>()
const file = ref<File>()
const name = ref('')
const description = ref('')
const saving = ref(false)

function open(row?: HistoryRoute, plan?: RouteFile) {
  editing.value = row
  drawing.value = plan
  file.value = undefined
  name.value = row?.name || ''
  description.value = row?.description || ''
  visible.value = true
}
defineExpose({ open })

function choose(event: Event) {
  file.value = (event.target as HTMLInputElement).files?.[0]
  if (file.value && !name.value) name.value = file.value.name.replace(/\.km[lz]$/i, '').slice(0, 80)
}

async function save() {
  if (saving.value) return
  if (!name.value.trim()) return ElMessage.warning('请填写航线名称')
  if (!editing.value && !drawing.value && !file.value) return ElMessage.warning('请选择航线文件')
  saving.value = true
  try {
    const metadata = { name: name.value.trim(), description: description.value.trim() }
    const result = editing.value
      ? await updateHistory({ ...await getHistoryById(editing.value.id), ...metadata })
      : await insertHistory({ ...(drawing.value || await importRoute(file.value!)), ...metadata })
    if (result !== 1) throw new Error('航线未保存，请刷新后重试')
    visible.value = false
    ElMessage.success('航线已保存到历史航线管理')
    emit('saved')
  } catch (error) {
    ElMessage.error(error instanceof Error && !('isAxiosError' in error) ? error.message : '保存失败，请检查航线服务后重试')
  } finally {
    saving.value = false
  }
}
</script>

<template>
  <el-dialog v-model="visible" class="command-dialog" append-to-body destroy-on-close
    :title="editing ? '编辑航线' : drawing ? '保存航线' : '新增航线'" width="min(440px, 94vw)"
    :close-on-click-modal="!saving" :close-on-press-escape="!saving" :show-close="!saving">
    <form id="route-form" class="route-form" @submit.prevent="save">
      <label v-if="!editing && !drawing">航线文件
        <input type="file" accept=".kml,.kmz" required @change="choose"/>
        <small>支持 KML、KMZ 文件，最大 16 MB</small>
      </label>
      <p v-if="drawing">以 KML 保存航点坐标和当前航线高度。</p>
      <label>航线名称<input class="command-field" v-model="name" maxlength="80" required placeholder="填写航线名称"/></label>
      <label>描述<textarea class="command-field" v-model="description" maxlength="500" rows="3" placeholder="选填"/></label>
    </form>
    <template #footer>
      <el-button :disabled="saving" @click="visible = false">取消</el-button>
      <el-button type="primary" native-type="submit" form="route-form" :loading="saving">保存</el-button>
    </template>
  </el-dialog>
</template>

<style scoped>
.route-form, label { display:grid; gap:8px; min-width:0 }
.route-form { gap:18px; }
input, textarea { width:100%; min-width:0; resize:vertical; }
input::file-selector-button { background:var(--command-raised); color:var(--command-text); border:1px solid var(--command-border); border-radius:5px; padding:7px 12px; cursor:pointer; margin-right:10px; }
p, small { color:var(--command-muted); font-size:13px; line-height:1.6; }
</style>
