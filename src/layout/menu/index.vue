<template>
  <template v-for="item in menuList" :key="item.path">
    <template v-if="!item.meta?.hidden">
      <el-menu-item v-if="!item.children?.length" :index="item.path">
        <el-icon v-if="item.meta?.icon"><component :is="item.meta.icon" /></el-icon>
        <span>{{ item.meta?.title }}</span>
      </el-menu-item>
      <el-menu-item v-else-if="item.children.length === 1 && !item.children[0].meta?.hidden" :index="item.children[0].path">
        <el-icon v-if="item.children[0].meta?.icon"><component :is="item.children[0].meta.icon" /></el-icon>
        <span>{{ item.children[0].meta?.title }}</span>
      </el-menu-item>
      <el-sub-menu v-else-if="item.children.length > 1" :index="item.path">
        <template #title>
          <el-icon v-if="item.meta?.icon"><component :is="item.meta.icon" /></el-icon>
          <span>{{ item.meta?.title }}</span>
        </template>
        <Menu :menu-list="item.children" />
      </el-sub-menu>
    </template>
  </template>
</template>

<script setup lang="ts">
import type { RouteRecordRaw } from 'vue-router'

defineOptions({ name: 'Menu' })
defineProps<{ menuList: RouteRecordRaw[] }>()
</script>
