<template>
  <div class="command-shell">
    <header class="command-header">
      <RouterLink to="/home" class="command-brand" aria-label="智安慧翼首页">
        <Logo />
      </RouterLink>
      <nav class="command-nav" aria-label="主导航">
        <el-menu
          mode="horizontal"
          menu-trigger="click"
          popper-class="command-menu-popper"
          :ellipsis="false"
          :default-active="route.path"
          router
        >
          <Menu :menu-list="userStore.menuRoutes" />
        </el-menu>
      </nav>
      <Setting class="command-account" />
    </header>
    <div class="command-context">
      <Breadcrumb :show-fold="false" />
    </div>
    <main class="layout_main">
      <Main />
    </main>
  </div>
</template>

<script setup lang="ts">
import { RouterLink, useRoute } from 'vue-router'
import useUserStore from '@/store/modules/user'
import Logo from './logo/index.vue'
import Main from './main/index.vue'
import Menu from './menu/index.vue'
import Breadcrumb from './tabbar/breadcrumb/index.vue'
import Setting from './tabbar/setting/index.vue'

const route = useRoute()
const userStore = useUserStore()
</script>

<style scoped>
.command-shell {
  display: flex;
  flex-direction: column;
  height: 100vh;
  height: 100dvh;
  min-width: 0;
  color: var(--command-text);
  background: var(--command-background);
  font-family: "Microsoft YaHei UI", "PingFang SC", system-ui, sans-serif;
}

.command-header {
  flex: none;
  display: grid;
  grid-template-columns: auto minmax(0, 1fr) auto;
  align-items: center;
  column-gap: clamp(10px, 1.8vw, 30px);
  min-height: 63px;
  padding: 7px clamp(14px, 3vw, 48px);
  border-bottom: 1px solid var(--command-border);
  background: var(--command-header);
}

.command-brand { text-decoration: none; white-space: nowrap; }
.command-brand :deep(.logo) { height: auto; padding: 0; gap: 9px; }
.command-brand :deep(.logo-img) { width: 38px; height: 38px; margin: 0; object-fit: contain; }
.command-brand :deep(.logo-title) { margin: 0; color: var(--command-text); font: 700 18px/1.2 "Microsoft YaHei UI", "PingFang SC", sans-serif; }

.command-nav { min-width: 0; overflow-x: auto; overflow-y: hidden; scrollbar-width: thin; scrollbar-color: var(--command-border) transparent; }

.command-nav :deep(.el-menu) {
  --el-menu-bg-color: transparent;
  --el-menu-text-color: var(--command-muted);
  --el-menu-active-color: var(--command-accent);
  --el-menu-hover-text-color: var(--command-accent);
  --el-menu-hover-bg-color: var(--command-accent-soft);
  --el-menu-horizontal-height: 43px;
  width: max-content;
  margin: 0 auto;
  gap: 4px;
  border: 0;
}

.command-nav :deep(.el-menu--horizontal > .el-menu-item),
.command-nav :deep(.el-menu--horizontal > .el-sub-menu > .el-sub-menu__title) {
  border: 0;
  border-radius: 7px;
  padding: 0 11px;
  font-size: 14px;
}

.command-nav :deep(.el-menu--horizontal > .el-menu-item.is-active),
.command-nav :deep(.el-menu--horizontal > .el-sub-menu.is-active > .el-sub-menu__title) {
  color: var(--command-accent);
  background: var(--command-accent-soft);
}

.command-nav :deep(.el-menu .el-icon) { margin-right: 5px; }
.command-nav :deep(.el-menu .el-sub-menu__icon-arrow) { margin-right: 0; }
.command-nav :deep(.el-menu-item:focus-visible),
.command-nav :deep(.el-sub-menu__title:focus-visible),
.command-brand:focus-visible { outline: 2px solid var(--command-accent); outline-offset: -2px; }

.command-context {
  flex: none;
  padding: 0 clamp(14px, 3vw, 48px);
  border-bottom: 1px solid var(--command-border);
  background: var(--command-header);
}

.command-context :deep(.breadcrumb-container) {
  width: 100%;
  height: auto;
  min-height: 39px;
  margin: 0;
  padding: 0;
  border: 0;
  background: transparent;
  box-shadow: none;
}

.command-context :deep(.breadcrumb-container::before),
.command-context :deep(.icon-wrapper),
.command-context :deep(.route-title::after) { display: none; }
.command-context :deep(.breadcrumb-item) { padding: 0; }
.command-context :deep(.route-title) { font-size: 13px; color: var(--command-muted); text-shadow: none; }
.command-context :deep(.el-breadcrumb__separator) { color: var(--command-muted); }
.command-context :deep(.weather-container) { margin-left: auto; padding: 0; border: 0; background: transparent; box-shadow: none; }
.command-context :deep(.weather-text),
.command-context :deep(.weather-city) { color: var(--command-muted); text-shadow: none; }

.command-header :deep(.setting-container) { padding: 0; gap: 8px; white-space: nowrap; }
.command-header :deep(.tech-btn) { box-shadow: none; }
.command-header :deep(.avatar-wrapper) { background: var(--command-accent-soft); color: var(--command-accent); }
.command-header :deep(.avatar-wrapper:hover) { box-shadow: none; transform: none; }
.command-header :deep(.tech-btn:focus-visible),
.command-header :deep(.user-name:focus-visible) { outline: 2px solid var(--command-accent); outline-offset: 2px; }

.layout_main {
  flex: 1;
  min-height: 0;
  min-width: 0;
  overflow: auto;
  /* Treat the space below the navigation as the viewport for legacy map overlays. */
  contain: layout;
}

@media (max-width: 960px) {
  .command-header { grid-template-columns: minmax(0, 1fr) auto; row-gap: 6px; }
  .command-nav { grid-column: 1 / -1; grid-row: 2; }
  .command-nav :deep(.el-menu) { margin: 0; }
  .command-account { grid-column: 2; grid-row: 1; }
}

@media (max-width: 480px) {
  .command-context :deep(.breadcrumb-container) { gap: 8px; }
  .command-context :deep(.weather-city) { display: none; }
  .command-header :deep(.avatar-wrapper) { display: none; }
}
</style>
