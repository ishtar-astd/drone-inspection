import { defineStore } from "pinia";

const useModeChangeStore = defineStore("ModeChange", {
    state:()=>{
        return{
            is_lineMode:true, // 是否是航线模式
        }
    },
    actions:{
        // 切换模式
        toggleMode(){
            this.is_lineMode = !this.is_lineMode
            console.log('是否处于航线模式:', this.is_lineMode)
            localStorage.setItem('is_lineMode', this.is_lineMode)
        }
    }
});
export default useModeChangeStore;