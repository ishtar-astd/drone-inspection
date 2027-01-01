<script setup lang="ts">
import { Brush, Check } from '@element-plus/icons-vue'
import { themes, currentTheme, applyTheme } from '@/styles/theme'
</script>

<template>
  <el-dropdown trigger="click" placement="bottom-end" popper-class="theme-menu" @command="applyTheme">
    <button class="theme-trigger" type="button" aria-label="切换主题" :title="'切换主题 · ' + currentTheme.name">
      <el-icon><Brush/></el-icon><span>{{ currentTheme.name }}</span>
    </button>
    <template #dropdown>
      <el-dropdown-menu>
        <el-dropdown-item v-for="theme in themes" :key="theme.key" :command="theme">
          <span class="swatches"><i v-for="color in theme.palette" :key="color" :style="{backgroundColor:color}"/></span>
          {{ theme.name }}
          <el-icon v-if="theme.key === currentTheme.key"><Check/></el-icon>
        </el-dropdown-item>
      </el-dropdown-menu>
    </template>
  </el-dropdown>
</template>

<style scoped>
.theme-trigger {
  display:inline-flex; align-items:center; justify-content:center; gap:6px; height:28px; padding:0 9px;
  border:1px solid var(--command-border); border-radius:var(--command-radius);
  font:500 12px "Microsoft YaHei UI", sans-serif; cursor:pointer;
  color:var(--command-text); background:var(--command-panel);
}
.theme-trigger:hover,.theme-trigger:focus-visible { color:var(--command-accent); border-color:currentColor; }
.theme-trigger .el-icon { font-size:15px; }
.swatches { display:flex; border:1px solid var(--command-border); border-radius:3px; overflow:hidden; }
.swatches i { width:13px; height:16px; }
@media(max-width:1180px) {
  .command-account .theme-trigger span { display:none; }
  .command-account .theme-trigger { padding:0; width:28px; }
}
</style>
