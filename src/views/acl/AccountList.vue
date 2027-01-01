<script setup lang="ts">
import { computed, onMounted, ref, watch } from 'vue'
import { useMediaQuery } from '@vueuse/core'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Plus, Refresh, Key, DocumentChecked } from '@element-plus/icons-vue'
import { access, type AccessList, type User, type Role, type Review } from '@/api/access'
import ManagementList from './ManagementList.vue'
import AccessEditor from './AccessEditor.vue'

const props = defineProps<{ mode: 'user' | 'role' | 'review' }>()
const compact = useMediaQuery('(max-width: 720px)')
const section = {
  user: { path: 'users', title: '用户管理', heading: '用户列表', placeholder: '用户名、角色、邮箱或通讯账号' },
  role: { path: 'roles', title: '角色管理', heading: '角色与权限', placeholder: '搜索角色名或职责说明' },
  review: { path: 'reviews', title: '审核管理', heading: '入驻申请', placeholder: '申请人、邮箱或审核人' },
}[props.mode]
const statusLabel = { pending: '待审核', approved: '已通过', rejected: '已驳回' }
const filters = {
  user: { '1': 'Web 端', '2': 'Pilot 端' },
  role: { system: '内置角色', custom: '自定义角色' },
  review: statusLabel,
}[props.mode]
const list = ref<AccessList>()
const editor = ref<{ user?: User, role?: Role, review?: Review }>()
const loading = ref(true)
const error = ref('')
const filter = ref('')
const keyword = ref('')
const page = ref(1)
const pageSize = 12
const roles = computed(() => list.value?.roles || [])
const rows = computed<(User | Role | Review)[]>(() => props.mode === 'role' ? roles.value : list.value?.rows || [])
const filtered = computed(() => {
  const text = keyword.value.trim().toLowerCase()
  return rows.value.filter(row => {
    const type = 'user_id' in row ? String(row.user_type) :
      'name' in row ? (row.kind ? 'system' : 'custom') : row.status
    if (filter.value && filter.value !== type) return false
    const fields = 'user_id' in row ? [row.username, row.email, row.mqtt_username, row.role_name]
      : 'name' in row ? [row.name, row.description] : [row.username, row.email, row.reviewed_by]
    return fields.join(' ').toLowerCase().includes(text)
  })
})
const visible = computed(() => filtered.value.slice((page.value - 1) * pageSize, page.value * pageSize))
const subtitle = computed(() => {
  const info = list.value
  if (!info) return loading.value ? '正在连接工作空间…' : '工作空间'
  const summary = props.mode === 'user' ? (info.view_users ? rows.value.length + ' 位用户' : '仅显示本人资料')
    : props.mode === 'role' ? roles.value.length + ' 个角色'
      : rows.value.filter(r => 'status' in r && r.status === 'pending').length + ' 项待审核'
  return info.workspace_name + '  /  ' + summary
})

const dateTime = (ms?: number) => ms ? new Date(Number(ms)).toLocaleString('sv-SE').slice(0, 16) : '—'
const rights = (role: Role) => role.kind === 'admin' ? '管理用户、角色和审核' :
  [role.view_users && '查看用户', role.review_users && '审核申请'].filter(Boolean).join('、') || '查看本人资料'

function details(row: User | Role | Review) {
  if ('user_id' in row) return {
    账号类型: row.user_type === 1 ? 'Web 端' : 'Pilot 端', 角色: row.role_name,
    邮箱: row.email, VIP: row.is_vip ? '是' : '否', 通讯账号: row.mqtt_username,
    创建时间: dateTime(row.create_time), 最近登录: dateTime(row.last_login),
  }
  if ('name' in row) return {
    角色类型: row.kind ? '内置' : '自定义', 权限: rights(row), 职责说明: row.description,
    成员数: String(row.members), 创建时间: dateTime(row.created_at),
  }
  return {
    状态: statusLabel[row.status], 邮箱: row.email, 提交时间: dateTime(row.created_at),
    审核人: row.reviewed_by, 审核时间: dateTime(row.reviewed_at), 审核意见: row.note,
  }
}

async function refresh(message?: string) {
  if (message) ElMessage.success(message)
  loading.value = true
  error.value = ''
  try {
    list.value = await access<AccessList>(section.path)
    page.value = Math.min(page.value, Math.max(1, Math.ceil(filtered.value.length / pageSize)))
  } catch (e) {
    list.value = undefined
    error.value = (e as Error).message
  } finally {
    loading.value = false
  }
}
async function remove(row: User | Role) {
  const user = 'user_id' in row
  try {
    await ElMessageBox.confirm(user ? '删除用户「' + row.username + '」后，该账号将无法登录。' :
      '确定删除角色「' + row.name + '」？', '确认删除', {
      customClass: 'command-dialog', confirmButtonText: '确认删除', cancelButtonText: '取消', type: 'warning',
    })
    await access(user ? 'users/' + row.user_id : 'roles/' + row.id, 'DELETE')
    await refresh('已删除')
  } catch (e) {
    if (e instanceof Error) ElMessage.error(e.message)
  }
}
async function showCode() {
  try {
    const code = await access<string>('bind-code')
    await ElMessageBox.alert(code ? '申请码为 ' + code + '，请仅提供给受邀人。' : '当前工作空间尚未配置申请码。', '工作空间申请码',
      { customClass: 'command-dialog', confirmButtonText: '关闭' })
  } catch (e) {
    if (e instanceof Error) ElMessage.error(e.message)
  }
}
watch([keyword, filter], () => { page.value = 1 })
onMounted(() => refresh())
</script>

<template>
  <ManagementList v-model:search="keyword" :title="section.title" :heading="section.heading"
    :placeholder="section.placeholder" :subtitle="subtitle" :visible="visible.length"
    :total="rows.length" :error="error" :loading="loading" @retry="refresh()">
    <template #actions>
      <div class="command-actions">
        <el-button :icon="Refresh" :disabled="loading" @click="refresh()">刷新</el-button>
        <el-button v-if="list?.admin && mode !== 'role'" :icon="Key" @click="showCode">申请码</el-button>
        <el-button v-if="list?.admin && mode !== 'review'" type="primary" :icon="Plus" @click="editor = {}">
          {{ mode === 'user' ? '新增用户' : '新增角色' }}
        </el-button>
      </div>
    </template>
    <template #filters>
      <select v-model="filter" class="command-field" aria-label="筛选列表">
        <option value="">{{ mode === 'review' ? '全部状态' : '全部类型' }}</option>
        <option v-for="(label, key) in filters" :value="String(key)" :key="key">{{ label }}</option>
      </select>
    </template>
    <div v-if="mode === 'review' && !rows.length" class="management-empty">
      <el-icon><DocumentChecked/></el-icon>
      <strong>暂无入驻申请</strong>
      <span>用户在登录页提交注册申请后，会显示在这里。</span>
    </div>
    <div v-else-if="compact" class="access-cards">
      <p v-if="!visible.length" class="management-empty">没有找到匹配的记录</p>
      <article v-for="row in visible" :key="'user_id' in row ? row.user_id : row.id">
        <header>
          <strong>{{ 'name' in row ? row.name : row.username }}</strong>
          <div v-if="'user_id' in row && list?.admin" class="command-actions">
            <el-button link type="primary" @click="editor = { user: row }">编辑</el-button>
            <el-button link type="danger" v-if="row.user_id !== list.current_id" @click="remove(row)">删除</el-button>
          </div>
          <div v-else-if="'name' in row && !row.kind && list?.admin" class="command-actions">
            <el-button link type="primary" @click="editor = { role: row }">编辑</el-button>
            <el-button link type="danger" @click="remove(row)">删除</el-button>
          </div>
          <el-button v-else-if="'status' in row && row.status === 'pending'" link type="primary" @click="editor = { review: row }">审核</el-button>
        </header>
        <dl>
          <template v-for="(value,label) in details(row)" :key="label">
            <dt>{{ label }}</dt><dd>{{ value || '—' }}</dd>
          </template>
        </dl>
      </article>
    </div>
    <el-table v-else :data="visible" empty-text="没有找到匹配的记录" class="access-table">
      <template v-if="mode === 'user'">
        <el-table-column label="用户 / 邮箱" min-width="190" show-overflow-tooltip>
          <template #default="{ row }">
            <b>{{ row.username }}</b>
            <span class="self" v-if="row.user_id === list?.current_id">本人</span>
            <small v-if="row.email">{{ row.email }}</small>
          </template>
        </el-table-column>
        <el-table-column label="账号类型" width="112">
          <template #default="{ row }"><span class="command-status">{{ row.user_type === 1 ? 'Web 端' : 'Pilot 端' }}</span></template>
        </el-table-column>
        <el-table-column prop="role_name" label="角色" min-width="160" show-overflow-tooltip/>
        <el-table-column label="VIP" width="82">
          <template #default="{ row }">{{ row.is_vip ? '是' : '否' }}</template>
        </el-table-column>
        <el-table-column label="通讯账号" min-width="134" show-overflow-tooltip>
          <template #default="{ row }">{{ row.mqtt_username || '—' }}</template>
        </el-table-column>
        <el-table-column label="创建时间" min-width="165">
          <template #default="{ row }">{{ dateTime(row.create_time) }}</template>
        </el-table-column>
        <el-table-column label="最近登录" min-width="165">
          <template #default="{ row }">{{ dateTime(row.last_login) }}</template>
        </el-table-column>
        <el-table-column v-if="list?.admin" label="操作" fixed="right" width="132">
          <template #default="{ row }">
            <div class="command-actions">
              <el-button link type="primary" @click="editor = { user: row }">编辑</el-button>
              <el-button v-if="row.user_id !== list.current_id" link type="danger" @click="remove(row)">删除</el-button>
            </div>
          </template>
        </el-table-column>
      </template>
      <template v-else-if="mode === 'role'">
        <el-table-column label="角色名" min-width="180" show-overflow-tooltip>
          <template #default="{ row }"><b>{{ row.name }}</b></template>
        </el-table-column>
        <el-table-column label="角色类型" width="122">
          <template #default="{ row }"><span class="command-status">{{ row.kind ? '内置' : '自定义' }}</span></template>
        </el-table-column>
        <el-table-column label="信息管理权限" min-width="190">
          <template #default="{ row }">{{ rights(row) }}</template>
        </el-table-column>
        <el-table-column label="职责说明" min-width="195" prop="description" show-overflow-tooltip/>
        <el-table-column label="成员数" prop="members" width="95"/>
        <el-table-column label="创建时间" min-width="165">
          <template #default="{ row }">{{ dateTime(row.created_at) }}</template>
        </el-table-column>
        <el-table-column v-if="list?.admin" label="操作" fixed="right" width="132">
          <template #default="{ row }">
            <small v-if="row.kind">系统内置</small>
            <div v-else class="command-actions">
              <el-button link type="primary" @click="editor = { role: row }">编辑</el-button>
              <el-button link type="danger" @click="remove(row)">删除</el-button>
            </div>
          </template>
        </el-table-column>
      </template>
      <template v-else>
        <el-table-column label="申请人" min-width="220" show-overflow-tooltip>
          <template #default="{ row }"><b>{{ row.username }}</b><small>{{ row.email }}</small></template>
        </el-table-column>
        <el-table-column label="提交时间" min-width="165">
          <template #default="{ row }">{{ dateTime(row.created_at) }}</template>
        </el-table-column>
        <el-table-column label="状态" width="105">
          <template #default="{ row }"><span class="command-status" :class="row.status">{{ statusLabel[row.status as Review['status']] }}</span></template>
        </el-table-column>
        <el-table-column label="审核人" min-width="125" show-overflow-tooltip>
          <template #default="{ row }">{{ row.reviewed_by || '—' }}</template>
        </el-table-column>
        <el-table-column label="审核时间" min-width="165">
          <template #default="{ row }">{{ dateTime(row.reviewed_at) }}</template>
        </el-table-column>
        <el-table-column label="审核意见" min-width="170" show-overflow-tooltip>
          <template #default="{ row }">{{ row.note || '—' }}</template>
        </el-table-column>
        <el-table-column label="操作" fixed="right" width="112">
          <template #default="{ row }">
            <el-button v-if="row.status === 'pending'" type="primary" link @click="editor = { review: row }">审核</el-button>
            <small v-else>已处理</small>
          </template>
        </el-table-column>
      </template>
    </el-table>
    <template #pagination>
      <el-pagination v-if="filtered.length > pageSize" v-model:current-page="page" layout="prev,pager,next"
        :page-size="pageSize" :total="filtered.length" :pager-count="5"/>
    </template>
  </ManagementList>
  <AccessEditor v-if="editor && list" v-bind="editor" :roles="roles" :current="list.current_id"
    :mode="mode" @close="editor = undefined" @saved="refresh"/>
</template>

<style scoped>
.access-table small { display:block; color:var(--command-muted); font-size:12px; }
.access-table b { font-weight:600; }
.self { margin-left:8px; font-size:12px; color:var(--command-accent); }
.pending { color:var(--command-amber); background:var(--command-amber-soft); }
.approved { color:var(--command-green); background:var(--command-green-soft); }
.rejected { color:var(--command-danger); }
.access-cards article { padding:14px; border-bottom:1px solid var(--command-border); }
.access-cards header { display:flex; align-items:center; justify-content:space-between; gap:12px; }
.access-cards .command-actions { flex-shrink:0; }
.access-cards .el-button--danger { color:var(--command-danger); }
.access-cards strong { font-size:16px; overflow-wrap:anywhere; }
.access-cards dl { display:grid; grid-template-columns:5em minmax(0,1fr); gap:5px 10px; margin:10px 0 0; font-size:13px; }
.access-cards dt { color:var(--command-muted); }
.access-cards dd { margin:0; overflow-wrap:anywhere; }
</style>
