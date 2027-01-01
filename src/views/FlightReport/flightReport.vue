<script setup>
import { computed } from 'vue'
import { useRoute } from 'vue-router'
import buildingModel from './building.vue'
import VideoReportView from './VideoReportView.vue'
import tankModel from './tank.vue'
import livestockModel from './livestock.vue'
import peopleModel from './people.vue'
import schoolModel from './school.vue'
import { RouteType } from '@/types/route-type-change'
import useTypeChangeStore from '@/store/flightTypeChange/typeChange'
const typeChangeStore = useTypeChangeStore()
const route = useRoute()
const reportType = computed(() => route.query.inspection === 'building' ? RouteType.BUILDING : typeChangeStore.flightType)
</script>
<template>
    <VideoReportView v-if="route.query.inspection === 'video'" />
    <buildingModel v-else-if="reportType === RouteType.BUILDING" />
    <div v-else-if="reportType === RouteType.PERSON">
        <peopleModel/>
    </div>
    <div v-else-if="reportType === RouteType.LIVESTOCK">
        <livestockModel/>
    </div>
    <div v-else-if="reportType === RouteType.TANK">
        <tankModel/>
    </div>
    <div v-else-if="reportType === RouteType.SCHOOL">
        <schoolModel/>
    </div>
</template>
<style scoped >

</style>
