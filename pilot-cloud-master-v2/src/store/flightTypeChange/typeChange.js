import { defineStore } from 'pinia'
import { RouteType } from '@/types/route-type-change'
const useTypeChangeStore = defineStore('typeChange', {
    state: () => ({
        flightType: RouteType.BUILDING,
    }),
    actions: {
        changeFlightType(type) {
            this.flightType = type
        },
    }
})

export default useTypeChangeStore
