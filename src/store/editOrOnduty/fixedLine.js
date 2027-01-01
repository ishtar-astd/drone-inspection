import {defineStore} from 'pinia'

const useFixedLineStore = defineStore('Point', {
        // 判断是编辑还是任务执行状态
        state: () => {
            return {
                is_edit: true, // 是否是编辑模式
                pointList: [], // 航点列表
            }
        },
        actions:{
            // 切换编辑模式
            toggleEdit() {
                this.is_edit = !this.is_edit
                console.log('是否处于编辑模式:', this.is_edit)
                localStorage.setItem('is_edit', this.is_edit)
            },
        }
})
export default useFixedLineStore