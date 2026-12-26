<template>
    <div class="logo" v-if="setting.logoHidden">
        <img :src="setting.logo" alt="" class="logo-img">
        <!-- 折叠时隐藏文字 -->
        <p v-if="!fold" class="logo-title">智安慧翼</p >
    </div>
</template>

<script setup lang="ts">
import setting from '@/setting';
// 接收父组件传递的折叠状态
defineProps({
    fold: {
        type: Boolean,
        default: false // 默认不折叠（显示文字）
    }
});
</script>

<script lang="ts">
export default {
    name: "Logo"
}
</script>

<style scoped lang="scss">
.logo {
    width: 100%;
    height: $base-menu-logo-height;
    color: $base-logo-color;
    display: flex;
    align-items: center;
    padding: 10px;

    .logo-img {
        width: 65px;
        height: 56px;
        // 折叠时居中显示图片
        margin: 0 auto;
    }

    .logo-title {
        font-size: $base-logo-title-fontSize;
        margin-left: 10px;
        font-family: 宋体;
        font-weight: 700;
    }
}
</style>