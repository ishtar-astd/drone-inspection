// 航线管理仓库
import { defineStore } from 'pinia'

const useLineManagerStore = defineStore('LineManagerStore', {
    state: () => {
        return {
            // 航线列表
            lineList: [],
            // 航线总数
            lineTotal: 0,
            // 航线详情
            lineDetail: {},
            // 航线状态
            lineStatus: [],
            // 航线类型
            lineType: [],
            // 航线坐标点集
            linePointList: [],
        }
    },
    actions: {
    }
},
)

export default useLineManagerStore