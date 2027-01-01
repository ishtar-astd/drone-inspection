<script setup lang="ts">
import ThemeDrawing from '@/components/ThemeDrawing.vue'
import { Search } from '@element-plus/icons-vue'

defineProps<{
  title: string
  heading: string
  subtitle: string
  placeholder: string
  visible: number
  total: number
  loading?: boolean
  error?: string
}>()
const search = defineModel<string>('search', { required: true })
defineEmits(['retry'])
</script>

<template>
  <section class="command-view management-view">
    <header class="command-page-heading">
      <ThemeDrawing/>
      <div><h1>{{ title }}</h1><p>{{ subtitle }}</p></div>
      <slot name="actions"/>
    </header>
    <section class="command-panel" :aria-busy="loading">
      <header class="command-panel-heading">
        <h2>{{ heading }}</h2>
        <div class="command-actions">
          <label class="list-search command-field">
            <el-icon><Search/></el-icon>
            <input type="search" v-model="search" :placeholder="placeholder" :aria-label="placeholder"/>
          </label>
          <slot name="filters"/>
        </div>
      </header>
      <div v-if="loading" role="status" class="list-message">正在加载{{ heading }}…</div>
      <div v-else-if="error" role="alert" class="list-message">
        {{ error }}
        <el-button @click="$emit('retry')">重新加载</el-button>
      </div>
      <slot v-else/>
      <footer v-if="!error" class="management-footer">
        <span>显示 {{ visible }} 条，共 {{ total }} 条</span>
        <slot name="pagination"/>
      </footer>
    </section>
  </section>
</template>

<style scoped>
.list-search { display:flex; align-items:center; gap:8px; color:var(--command-muted); }
.list-search:focus-within { border-color:var(--command-accent); }
.list-search input { background:none; color:var(--command-text); border:none; outline:none; width:16em; max-width:54vw; font:inherit; }
.list-search input::placeholder { color:var(--command-muted); }
.list-message { min-height:160px; display:grid; justify-items:center; align-content:center; gap:12px; color:var(--command-muted); }
.management-footer { gap:10px; }
.management-footer :deep(.el-pagination) { --el-pagination-bg-color:transparent; --el-pagination-button-disabled-bg-color:transparent; }
</style>
