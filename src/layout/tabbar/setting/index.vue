<template>
  <div class="setting-container">
    <ThemePicker />
    <!-- 刷新按钮 -->
    <el-button 
      size="small" 
      icon="Refresh" 
      aria-label="刷新当前页面"
      circle 
      @click="updateRefsh" 
      class="tech-btn"
    ></el-button>
    <!-- 全屏按钮 -->
    <el-button 
      size="small" 
      icon="FullScreen" 
      aria-label="切换全屏"
      circle 
      @click="fullScreen" 
      class="tech-btn"
    ></el-button>
    <!-- 用户头像 -->
    <div class="avatar-wrapper">
      <img 
        v-if="userStore.avatar"
        :src="userStore.avatar" 
        alt="用户头像"
        class="user-avatar"
      >
      <el-icon v-else aria-hidden="true"><UserFilled /></el-icon>
    </div>
    <!-- 下拉菜单 -->
    <el-dropdown class="user-dropdown" popper-class="command-account-popper">
      <span class="el-dropdown-link user-name">
        {{ userStore.username || '账户' }}
        <el-icon class="el-icon--right arrow-icon">
          <arrow-down />
        </el-icon>
      </span>
      <template #dropdown>
        <el-dropdown-menu class="tech-dropdown-menu">
          <el-dropdown-item 
            @click="logout" 
            class="dropdown-item"
          >
            退出登录
          </el-dropdown-item>
        </el-dropdown-menu>
      </template>
    </el-dropdown>
  </div>
</template>

<script setup lang="ts">
import ThemePicker from '@/components/ThemePicker.vue'
import { ELocalStorageKey } from '@/types'
import { useRouter } from 'vue-router';
import useUserStore from '@/store/modules/user';
import useLayOutSettingStore from '@/store/modules/setting';

const $router = useRouter();
const layoutSettingStore = useLayOutSettingStore();
const userStore = useUserStore();

// 刷新按钮点击回调
const updateRefsh = () => {
  layoutSettingStore.refsh = !layoutSettingStore.refsh;
};

// 全屏按钮点击的回调
const fullScreen = () => {
  let full = document.fullscreenElement;
  if (!full) {
    document.documentElement.requestFullscreen();
  } else {
    document.exitFullscreen();
  }
};

const logout = () => {
  Object.values(ELocalStorageKey).forEach(key => localStorage.removeItem(key))
  $router.replace('/login');
};
</script>

<script lang="ts">
export default {
  name: 'Setting',
};
</script>

<style scoped lang="scss">
// 外层容器
.setting-container {
  display: flex;
  align-items: center;
  padding: 0 16px;
  height: 100%;
  gap: 8px; // 元素间距
  position: relative;
}

// 科技感按钮样式
.tech-btn {
  --el-button-bg-color: var(--command-panel);
  --el-button-border-color: var(--command-border);
  --el-button-text-color: var(--command-accent);
  --el-button-hover-bg-color: var(--command-accent-soft);
  --el-button-hover-border-color: var(--command-accent);
  --el-button-hover-text-color: var(--command-accent-hover);
}

// 头像容器
.avatar-wrapper {
  width: 28px;
  height: 28px;
  border-radius: 50%;
  padding: 2px;
  background: var(--command-accent-soft);
  color: var(--command-accent);
  display: flex;
  align-items: center;
  justify-content: center;
}

// 用户头像
.user-avatar {
  width: 100%;
  height: 100%;
  border-radius: 50%;
  background: var(--command-header);
  object-fit: cover;
}

// 用户下拉菜单容器
.user-dropdown {
  margin-left: 4px;
}

// 用户名文字
.user-name {
  color: var(--command-accent);
  font-size: 14px;
  padding: 4px 8px;
  border-radius: 4px;
  transition: background-color 160ms ease, color 160ms ease;
  position: relative;

  &:hover {
    background: var(--command-accent-soft);
    color: var(--command-accent-hover);
  }
}

// 下拉箭头
.arrow-icon {
  color: inherit;
  transition: all 0.3s ease;

  .user-name:hover & {
    transform: rotate(180deg);
  }
}

// 下拉菜单面板
:global(.command-account-popper.el-popper),
:global(.command-account-popper .el-popper__arrow::before) {
  border-color: var(--command-border);
  background: var(--command-panel);
}

:global(.command-account-popper .tech-dropdown-menu) {
  border-radius: var(--command-radius);
  background: var(--command-panel);
}

// 下拉菜单项
:global(.command-account-popper .dropdown-item) {
  color: var(--command-text);
  margin: 0 4px;
  border-radius: 4px;
}

:global(.command-account-popper .dropdown-item:not(.is-disabled):is(:hover, :focus)) {
  background: var(--command-accent-soft);
  color: var(--command-accent);
}
</style>
