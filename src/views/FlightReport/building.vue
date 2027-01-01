<template>
  <article class="command-view mission-page">
    <header class="command-page-heading">
      <ThemeDrawing/>
      <div>
        <h1>{{ campus ? '无人机航线报告' : '建筑巡检台账' }}</h1>
        <p>{{ campus ? '东华理工大学（广兰校区）南区' : '小区建筑巡检区域' }} · 最近识别日期 {{ inspection.latestDate || '未登记' }}</p>
      </div>
      <div class="command-actions">
        <el-button :icon="Document" @click="router.push({name:'Data_analysis',query:{inspection:'video'}})">视频巡检报告</el-button>
        <el-button :icon="MapLocation" @click="router.push({ name: 'DangerArea' })">打开巡检地图</el-button>
        <el-button v-if="resultUrl" :icon="Refresh" :disabled="busy" @click="syncResults">同步识别成果</el-button>
        <el-button type="primary" :icon="Upload" :disabled="busy" @click="fileInput?.click()">导入 GeoJSON</el-button>
        <input ref="fileInput" type="file" hidden accept=".geojson,.json" @change="importFile">
      </div>
    </header>

    <div class="ledger-workspace">
      <section class="command-panel ledger-table" aria-label="建筑识别线索">
        <div class="command-panel-heading">
          <h2>建筑识别线索</h2>
          <select v-model="reviewFilter" class="command-field" aria-label="筛选核查状态">
            <option value="">全部状态</option>
            <option v-for="status in reviewStates" :key="status" :value="status">{{ status }}</option>
          </select>
        </div>
        <div v-if="visibleFindings.length" class="table-scroll">
          <table>
            <thead>
              <tr>
                <th scope="col">建筑类型</th><th scope="col">位置</th><th scope="col">轮廓面积</th>
                <th scope="col">置信度</th><th scope="col">核查状态</th><th scope="col">备注</th><th scope="col">操作</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="item in visibleFindings" :key="item.id" :class="{ editing: editingId === item.id }">
                <th scope="row">{{ item.category }}</th>
                <td>{{ item.location || findingCoordinate(item).slice(0, 2).map(value => value.toFixed(6)).join(', ') }}</td>
                <td>{{ formatArea(item) }}</td>
                <td>{{ item.confidence === null ? '—' : Math.round(item.confidence * 100) + '%' }}</td>
                <td>
                  <select v-if="editingId === item.id" v-model="statusDraft" class="command-field" aria-label="核查状态">
                    <option v-for="status in reviewStates" :key="status" :value="status">{{ status }}</option>
                  </select>
                  <span v-else class="command-status" :data-status="item.status">{{ item.status }}</span>
                </td>
                <td class="remarks-cell">
                  <input v-if="editingId === item.id" v-model="remarksDraft" class="command-field" type="text" aria-label="核查备注">
                  <span v-else>{{ item.remarks || '—' }}</span>
                </td>
                <td>
                  <div class="row-actions">
                    <template v-if="editingId === item.id">
                      <el-button link type="primary" @click="saveReview(item.id)">保存</el-button>
                      <el-button link @click="editingId = ''">取消</el-button>
                    </template>
                    <el-button v-else link type="primary" @click="editReview(item)">编辑</el-button>
                    <el-button link type="primary" @click="router.push({ name: 'DangerArea', query: { building: item.id } })">定位</el-button>
                  </div>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
        <div v-else class="ledger-empty">
          <el-icon><Document /></el-icon>
          <strong>{{ inspection.findings.length ? '当前状态下无线索' : '暂无建筑识别成果' }}</strong>
          <p>{{ inspection.findings.length ? '可切换筛选条件查看其他线索。' : '导入带 WGS84 地理坐标的 GeoJSON 文件。' }}</p>
        </div>
        <div class="table-count">显示 {{ visibleFindings.length }} 条，共 {{ inspection.findings.length }} 条</div>
      </section>

      <aside class="report-notes">
        <section class="command-panel report-card">
          <div class="command-panel-heading"><h2>巡检说明</h2></div>
          <ul>
            <li>从航拍成果提取疑似屋顶加建、建筑外扩和临时搭建线索。</li>
            <li>结合现场影像和审批资料核查建筑位置与范围。</li>
          </ul>
        </section>
        <section class="command-panel report-card">
          <div class="command-panel-heading"><h2>巡检影像</h2></div>
          <div v-if="examples.length" class="example-images">
            <figure v-for="item in examples" :key="item.id">
              <img :src="item.image" :alt="item.category + '巡检影像'" loading="lazy">
              <figcaption>{{ item.location || item.category }}</figcaption>
            </figure>
          </div>
          <p v-else>暂无关联巡检影像。</p>
        </section>
      </aside>
    </div>

    <BuildingInspectionStats />
    <div class="report-footer">
      <p>{{ inspection.findings.length ? '识别结果作为巡检线索，结合审批资料和现场核查形成结论。' : '暂无可用于核查的建筑识别成果。' }}</p>
      <el-button link @click="router.push('/home')">返回首页</el-button>
    </div>
  </article>
</template>

<script setup lang="ts">
import ThemeDrawing from '@/components/ThemeDrawing.vue'
import { computed, ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { Document, MapLocation, Refresh, Upload } from '@element-plus/icons-vue'
import BuildingInspectionStats from '@/components/BuildingInspectionStats.vue'
import { findingArea, findingCoordinate, resultUrl, reviewStates, useBuildingInspection, type BuildingFinding, type ReviewState } from '@/store/buildingInspection'

defineProps<{ campus?: boolean }>()
const router = useRouter()
const inspection = useBuildingInspection()
const examples = computed(() => inspection.findings.filter(item => item.image).slice(0, 3))
const fileInput = ref<HTMLInputElement>()
const busy = ref(false)
const editingId = ref('')
const statusDraft = ref<ReviewState>('待核查')
const remarksDraft = ref('')
const reviewFilter = ref<ReviewState | ''>('')
const visibleFindings = computed(() => inspection.findings.filter(item => !reviewFilter.value || item.status === reviewFilter.value))

function formatArea(item: BuildingFinding) {
  const value = findingArea(item)
  return value === null ? '—' : value.toFixed(1) + ' m²'
}

function editReview(item: BuildingFinding) {
  editingId.value = item.id
  statusDraft.value = item.status
  remarksDraft.value = item.remarks
}

function saveReview(id: string) {
  try {
    inspection.review(id, statusDraft.value, remarksDraft.value.trim())
    editingId.value = ''
  } catch {
    ElMessage.error('浏览器存储不可用，核查记录未保存。')
  }
}

async function loadResults(read: () => Promise<unknown>) {
  busy.value = true
  try {
    const count = inspection.importResults(await read())
    ElMessage.success(count ? '已读取 ' + count + ' 条建筑线索。' : '此次成果没有建筑线索。')
  } catch (error) {
    ElMessage.error(error instanceof Error ? error.message : '读取建筑成果失败。')
  } finally {
    busy.value = false
  }
}

async function importFile(event: Event) {
  const input = event.target as HTMLInputElement
  const file = input.files?.[0]
  if (!file) return
  if (file.size > 4 * 1024 * 1024) {
    ElMessage.warning('GeoJSON 文件请控制在 4 MB 以内。')
    input.value = ''
    return
  }
  await loadResults(async () => JSON.parse(await file.text()))
  input.value = ''
}

async function syncResults() {
  const endpoint = resultUrl
  if (!endpoint) return
  await loadResults(async () => {
    const response = await fetch(endpoint, { signal: AbortSignal.timeout(10000) })
    if (!response.ok) throw new Error('建筑成果接口返回 HTTP ' + response.status)
    return response.json()
  })
}
</script>

<style scoped>
.ledger-workspace { display: grid; grid-template-columns: minmax(0, 1fr) minmax(230px, 280px); gap: 10px; align-items: start; }
.ledger-table { overflow: hidden; }
.table-scroll { overflow-x: auto; }
table { width: 100%; border-collapse: collapse; text-align: left; }
th, td { padding: 10px 13px; border-bottom: 1px solid var(--command-border); }
thead { background: var(--command-header); color: var(--command-muted); }
th { font-weight: 650; }
td { white-space: nowrap; font-variant-numeric: tabular-nums; }
td:nth-child(2) { min-width: 135px; white-space: normal; }
tbody th { min-width: 122px; }
thead th { white-space: nowrap; }
tbody tr:hover, tbody tr.editing { background: var(--command-raised); }
.remarks-cell { min-width: 100px; max-width: 200px; white-space: normal; overflow-wrap: anywhere; }
.remarks-cell .command-field { width: 130px; }
.row-actions { display: flex; align-items: center; gap: 9px; }
.row-actions .el-button { color: var(--command-accent); }
.row-actions .el-button:hover { text-decoration: underline; }
.table-count { padding: 11px 14px; color: var(--command-muted); font-size: 13px; }
.ledger-empty { display: grid; justify-items: center; align-content: center; gap: 7px; min-height: 230px; padding: 25px; border-bottom: 1px solid var(--command-border); color: var(--command-muted); text-align: center; }
.ledger-empty .el-icon { width: 40px; height: 40px; border-radius: 8px; color: var(--command-accent); background: var(--command-accent-soft); font-size: 21px; }
.ledger-empty strong { color: var(--command-text); }
.report-notes { display: grid; gap: 10px; }
.report-card p, .report-card ul { padding: 11px 15px; color: var(--command-muted); }
.report-card ul { padding-left: 30px; list-style: disc; }
.report-card li + li { margin-top: 7px; }
.example-images { display: grid; gap: 9px; padding: 11px; }
.example-images img { display: block; width: 100%; max-height: 160px; border-radius: 6px; object-fit: contain; background: var(--command-background); }
.example-images figcaption { margin-top: 4px; color: var(--command-muted); font-size: 13px; }
.report-footer { display: flex; align-items: center; flex-wrap: wrap; justify-content: space-between; gap: 8px; color: var(--command-muted); font-size: 13px; }
.report-footer .el-button { color: var(--command-accent); }
@media (max-width: 1100px) {
  .ledger-workspace { grid-template-columns: minmax(0, 1fr); }
  .report-notes { grid-template-columns: repeat(2, minmax(0, 1fr)); }
}
@media (max-width: 560px) {
  .report-notes { grid-template-columns: minmax(0, 1fr); }
}
</style>
