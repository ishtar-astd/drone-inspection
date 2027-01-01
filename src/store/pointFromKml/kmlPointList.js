import { defineStore } from 'pinia'

const useKmlPointListStore = defineStore('pointFromKml', {
    state: () => {
        return {
            routerType: '', // 航线类型
            routeName: '',
            heights: [],
            pointFromKmlList: [], // 航点列表
            checkList:[], // 相片类型选择列表
            velocity: 0, // 飞行速度
            altitude: 0, // 飞行高度
            droneType: '', // 无人机型号
            heightMode:'', // 高度模式
            ellipsoidHeight:0, // 椭球高度
            relativeHeight:0,
            yawValue:'',// 无人机偏航角数据
            cameraPitchMode:'',// 航点间云台俯仰角控制模式
            finishAction:'',// 航点结束动作
            selectedId:-1, // 选中的航点id
        }
    },
    actions:{
        // 获得正确航点文件
        getCorrectedArray(stringArray){
            let coordinatesArrays = stringArray.map(str => JSON.parse(str));
            this.pointFromKmlList = coordinatesArrays
            console.log('航点列表:', this.pointFromKmlList)
            localStorage.setItem('pointFromKmlList', this.pointFromKmlList)
        },
        RestorePointList(){
            let newPointFromKmlList = this.pointFromKmlList
            localStorage.setItem('pointFromKmlList', newPointFromKmlList)
        },
        // 保存修改后的航线数据
        saveEditedRouterInfo(){
            const historyRouterInfo = {
                routeName: this.routeName,
                heights: this.heights,
                routerType: this.routerType,
                pointFromKmlList: this.pointFromKmlList,
                velocity: this.velocity,
                altitude: this.altitude,
                droneType: this.droneType,
                heightMode: this.heightMode,
                ellipsoidHeight: this.ellipsoidHeight,
                relativeHeight: this.relativeHeight,
                yawValue: this.yawValue,
                cameraPitchMode: this.cameraPitchMode,
                finishAction: this.finishAction
            }
            localStorage.setItem('historyRouterInfo', JSON.stringify(historyRouterInfo))
        }
    }
})

export default useKmlPointListStore