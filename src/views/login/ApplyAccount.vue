<script setup lang="ts">
import { reactive, ref } from 'vue'
import { ElMessage } from 'element-plus'
import { access, userHint, userPattern } from '@/api/access'

const visible = defineModel<boolean>({ required: true })
const emit = defineEmits<{ applied: [username: string] }>()
const blank = () => ({ bind_code: '', username: '', email: '', password: '' })
const form = reactive(blank())
const busy = ref(false)
const error = ref('')

async function submit() {
  if (busy.value) return
  busy.value = true
  error.value = ''
  try {
    await access('apply', 'POST', form)
    emit('applied', form.username)
    ElMessage.success('申请已提交，审核通过后可登录')
    visible.value = false
  } catch (e) {
    error.value = (e as Error).message
  } finally {
    busy.value = false
  }
}
</script>

<template>
  <el-dialog v-model="visible" class="command-dialog" destroy-on-close title="申请加入工作空间"
    width="min(428px, 92vw)" append-to-body :close-on-click-modal="false"
    :show-close="!busy" :close-on-press-escape="!busy" @closed="Object.assign(form, blank()); error = ''">
    <form class="access-form" @submit.prevent="submit">
      <p>向工作空间管理员获取申请码，审核通过后即可使用 Web 端。</p>
      <label>工作空间申请码<input class="command-field" required maxlength="64" v-model.trim="form.bind_code" autocomplete="off"></label>
      <label>用户名<input class="command-field" required :pattern="userPattern" :placeholder="userHint" :title="userHint" maxlength="32" v-model.trim="form.username" autocomplete="username"></label>
      <label>邮箱<input class="command-field" type="email" required maxlength="160" v-model.trim="form.email" autocomplete="email"></label>
      <label>密码<input class="command-field" type="password" required minlength="8" maxlength="128" placeholder="8–128 位" v-model="form.password" autocomplete="new-password"></label>
      <p v-if="error" role="alert">{{ error }}</p>
      <footer>
        <el-button @click="visible = false" :disabled="busy">取消</el-button>
        <el-button native-type="submit" type="primary" :loading="busy">提交申请</el-button>
      </footer>
    </form>
  </el-dialog>
</template>
