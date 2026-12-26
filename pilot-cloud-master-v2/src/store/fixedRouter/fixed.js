import { defineStore } from 'pinia'

const useFixedStore = defineStore('fixed', {
    state: () => ({
        jsonData: [],
        startPoint:NaN,
        endPoint:NaN,
        BeautedStart:NaN,
        BeautedEnd:NaN
    }),
    actions: {

    }
})

export default useFixedStore