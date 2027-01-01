<template>
    <div class="tabbar">
        <div class="tabbar_left">
            <Breadcrumb />
        </div>
        <div class="tabbar_right">
            <Setting />
        </div>
    </div>
</template>

<script setup lang="ts">
// import { vMiniWeather } from 'vue-mini-weather'
import Breadcrumb from './breadcrumb/index.vue'
import Setting from './setting/index.vue';
</script>


<script lang="ts">
export default {
    name: 'Tabbar',
    // components: {

    //     vMiniWeather

    // },
}
</script>

<style scoped lang="scss">
.tabbar {
    width: 100%;
    height: 100%;
    display: flex;
    justify-content: space-between;

    .tabbar_left {
        display: flex;
        align-items: center;
        margin-left: 10px;

    }

    .tabbar_right {
        display: flex;
        align-items: center;
    }
}
</style>