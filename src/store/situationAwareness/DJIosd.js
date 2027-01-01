import { defineStore } from "pinia";

// 存储websocket信息
export const useDJIosdStore = defineStore('DJIOSD',{
    state: () => {
        return {
            gatewayOSDCollection:[],
            gwLon:NaN,
            gwLat:NaN,
            deviceOSDCollection:[],
            droneLon:NaN,
            droneLat:NaN,
            dronePitch:NaN,
            droneRoll:NaN,
            droneYaw:NaN,
            dockOSDCollection:[],
            topologies:{}
        }
    },
    actions:{
        // 插入或更新gatewayWsOSD对象
        upsertGatewayWsOSD(gatewayWsOSD) {
            const index = this.gatewayOSDCollection.findIndex(item => item.data.sn === gatewayWsOSD.data.sn);
            if (index !== -1) {
            // 如果找到了，更新该对象
            this.gatewayOSDCollection[index] = gatewayWsOSD;
            } else {
            // 如果没有找到，插入新对象
            this.gatewayOSDCollection.push(gatewayWsOSD);
            }
            localStorage.setItem('gatewayOSDCollection',this.gatewayOSDCollection)
        },
        upsertDeviceWsOSD(deviceWsOSD) {
            const index = this.deviceOSDCollection.findIndex(item => item.data.sn === deviceWsOSD.data.sn);
            if (index !== -1) {
            // 如果找到了，更新该对象
            this.deviceOSDCollection[index] = deviceWsOSD;
            } else {
            // 如果没有找到，插入新对象
            this.deviceOSDCollection.push(deviceWsOSD);
            }
            localStorage.setItem('deviceOSDCollection',this.deviceOSDCollection)
        },
        upsertDockWsOSD(dockWsOSD) {
            const index = this.dockOSDCollection.findIndex(item => item.data.sn === dockWsOSD.data.sn);
            if (index !== -1) {
            // 如果找到了，更新该对象
            this.dockOSDCollection[index] = dockWsOSD;
            } else {
            // 如果没有找到，插入新对象
            this.dockOSDCollection.push(dockWsOSD);
            }
            localStorage.setItem('dockOSDCollection',this.dockOSDCollection)
        },
    }
})
// 不重复元素数组
    // 1. 将 Array 数组转化为 Set 对象
    //   const set = new Set(this.list)
    //   // 2. 调用 Set 对象的 delete 方法，移除对应的元素
    //   set.delete(this.kw)
    //   // 3. 调用 Set 对象的 add 方法，向 Set 中添加元素
    //   set.add(this.kw)
    //   // 4. 将 Set 对象转化为 Array 数组
    //   this.list= Array.from(set)