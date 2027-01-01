<script setup lang="ts">
import { computed, reactive, ref } from 'vue'
import { access, userHint, userPattern, type User, type Role, type Review } from '@/api/access'

const props = defineProps<{
  mode: 'user' | 'role' | 'review'
  roles: Role[]
  current: string
  user?: User
  role?: Role
  review?: Review
}>()
const emit = defineEmits(['close', 'saved'])
const user = reactive({
  username: props.user?.username || '',
  email: props.user?.email || '',
  mqtt_username: props.user?.mqtt_username || '',
  user_type: props.user?.user_type || 1,
  role_id: props.user?.role_id ?? props.roles.find(r => r.kind === 'member')?.id,
  is_vip: !!props.user?.is_vip,
})
const role = reactive({
  name: props.role?.name || '', description: props.role?.description || '',
  view_users: !!props.role?.view_users, review_users: !!props.role?.review_users,
})
const password = ref('')
const decision = reactive({ status: 'approved', note: '' })
const editingSelf = props.user?.user_id === props.current
const title = computed(() => props.review ? '审核申请' :
  (props.user || props.role ? '编辑' : '新增') + (props.mode === 'user' ? '用户' : '角色'))
const busy = ref(false)
const error = ref('')
const visible = ref(true)

async function submit() {
  if (busy.value) return
  busy.value = true
  error.value = ''
  try {
    if (props.review) {
      await access('reviews/' + props.review.id, 'POST', decision)
    } else if (props.mode === 'role') {
      if (props.role) await access('roles/' + props.role.id, 'PUT', role)
      else await access('roles', 'POST', role)
    } else if (props.user) {
      await access('users/' + props.user.user_id, 'PUT', user)
    } else {
      await access('users', 'POST', { ...user, password: password.value })
    }
    visible.value = false
    emit('saved', props.review ? (decision.status === 'approved' ? '已通过申请并创建用户' : '已驳回申请') : '已保存')
  } catch (e) {
    error.value = (e as Error).message
  } finally {
    busy.value = false
  }
}
</script>

<template>
  <el-dialog v-model="visible" :title="title" width="min(466px, 94vw)" append-to-body
    class="command-dialog" :close-on-click-modal="false" :show-close="!busy"
    :close-on-press-escape="!busy" @closed="emit('close')">
    <form class="access-form" @submit.prevent="submit">
      <template v-if="review">
        <div><b>{{ review.username }}</b><p>{{ review.email }}</p></div>
        <label>审核结果<select class="command-field" v-model="decision.status">
          <option value="approved">通过并创建 Web 普通成员</option>
          <option value="rejected">驳回申请</option>
        </select></label>
        <label>{{ decision.status === 'rejected' ? '驳回原因' : '审核意见（选填）' }}
          <textarea class="command-field" rows="3" maxlength="240" v-model.trim="decision.note" :required="decision.status === 'rejected'"/>
        </label>
      </template>
      <template v-else-if="mode === 'role'">
        <label>角色名<input class="command-field" v-model.trim="role.name" required maxlength="40"></label>
        <label>职责说明<textarea class="command-field" rows="3" maxlength="240" v-model.trim="role.description"/></label>
        <fieldset>
          <legend>信息管理权限</legend>
          <label><input type="checkbox" v-model="role.view_users">查看全部用户</label>
          <label><input type="checkbox" v-model="role.review_users">审核入驻申请</label>
        </fieldset>
        <p>所有成员都能查看自己的资料。新增、编辑和删除用户或角色仅限工作空间管理员。</p>
      </template>
      <template v-else>
        <label>用户名<input class="command-field" v-model.trim="user.username" required maxlength="32" :pattern="userPattern" :title="userHint" :placeholder="userHint" :disabled="editingSelf" autocomplete="off"></label>
        <label v-if="!props.user">初始密码<input type="password" class="command-field" v-model="password" required minlength="8" maxlength="128" placeholder="8–128 位" autocomplete="new-password"></label>
        <label>账号类型<select class="command-field" v-model="user.user_type" :disabled="editingSelf"
          @change="user.role_id = roles.find(r => r.kind === 'member')?.id">
          <option :value="1">Web 端</option><option :value="2">Pilot 端</option>
        </select></label>
        <label>所属角色<select class="command-field" v-model="user.role_id" required :disabled="editingSelf">
          <option v-for="item in roles" :key="item.id" :value="item.id" :disabled="item.kind === 'admin' && user.user_type !== 1">{{ item.name }}</option>
        </select></label>
        <label>邮箱<input type="email" class="command-field" maxlength="160" v-model.trim="user.email"></label>
        <label>通讯账号<input class="command-field" maxlength="32" v-model.trim="user.mqtt_username" autocomplete="off"></label>
        <label><input type="checkbox" v-model="user.is_vip">VIP 用户</label>
      </template>
      <p v-if="error" role="alert">{{ error }}</p>
      <footer>
        <el-button @click="visible = false" :disabled="busy">取消</el-button>
        <el-button native-type="submit" type="primary" :loading="busy">{{ review ? '提交审核' : '保存' }}</el-button>
      </footer>
    </form>
  </el-dialog>
</template>
