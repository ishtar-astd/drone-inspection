import { defineStore } from 'pinia'

const useVehicleNumStore = defineStore("vehicleNum",{
    state: () => ({
        totalCar: 0,
        totalVan: 0,
        totalBus: 0,
        totalTruck: 0,

        latestCar: 0,
        latestVan: 0,
        latestBus: 0,
        latestTruck: 0,

        maxCar: 0,
        maxVan: 0,
        maxBus: 0,
        maxTruck: 0,
    }),
    actions: {
        // 数据本地持久化
        setTotalNumToLocal() {
            localStorage.setItem("totalCar", this.totalCar)
            localStorage.setItem("totalVan", this.totalVan)
            localStorage.setItem("totalBus", this.totalBus)
            localStorage.setItem("totalTruck", this.totalTruck)
        },
        setLatestNumToLocal() {
            localStorage.setItem("latestCar", this.latestCar)
            localStorage.setItem("latestVan", this.latestVan)
            localStorage.setItem("latestBus", this.latestBus)
            localStorage.setItem("latestTruck", this.latestTruck)
        },
        setMaxNumToLocal() {
            localStorage.setItem("maxCar", this.maxCar)
            localStorage.setItem("maxVan", this.maxVan)
            localStorage.setItem("maxBus", this.maxBus)
            localStorage.setItem("maxTruck", this.maxTruck)
        }
    }
})
export default useVehicleNumStore