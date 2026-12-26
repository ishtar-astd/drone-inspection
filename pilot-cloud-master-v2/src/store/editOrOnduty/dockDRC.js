import { defineStore } from 'pinia'

const useDockDRCStore = defineStore('dockDRCArguments',{
    state: () => ({
        dockDRC: {
            dockDRCId: '',
            dockDRCType: '',
            dockDRCStatus: '',
            droneSubType: '',
            height:'',
            BackAltitude:'',
            RCLostActionType:'',
            PointAltitude:'',
        }
    }),
    actions: {
    }
})
export default useDockDRCStore