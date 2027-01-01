import {defineStore} from 'pinia'

const useShapefileStore = defineStore('Shapefile', {
    state:() =>{
        return {
            pointsFromShapefile: [], // shapefile解析出来的点
            state: true
        }
    },
    actions:{
        // 存储shapefile解析出来的点
        setPointsFromShapefile(points){
            this.pointsFromShapefile = points
            localStorage.setItem('pointsFromShapefile', this.pointsFromShapefile)
        }
    }
})

export default useShapefileStore