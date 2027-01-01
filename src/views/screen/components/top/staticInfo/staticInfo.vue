<script setup>
import buildingModel from './building.vue'
import tankModel from './tank.vue'
import livestockModel from './livestock.vue'
import peopleModel from './people.vue'
import useTypeChangeStore from '@/store/flightTypeChange/typeChange'
import { RouteType } from '@/types/route-type-change'
const typeChangeStore = useTypeChangeStore()
</script>
<template>
    <div v-if="typeChangeStore.flightType === RouteType.BUILDING || typeChangeStore.flightType === RouteType.SCHOOL">
        <buildingModel/>
    </div>
    <div v-if="typeChangeStore.flightType === 'person'">
        <peopleModel/>
    </div>
    <div v-if="typeChangeStore.flightType === 'livestock'">
        <livestockModel/>
    </div>
    <div v-if="typeChangeStore.flightType === 'tank'">
        <tankModel/>
    </div>
</template>
<style scoped >

</style>
