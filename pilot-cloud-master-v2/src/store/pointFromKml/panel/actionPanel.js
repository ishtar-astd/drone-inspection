import { defineStore } from "pinia";

const useActionPanelStore = defineStore("action", {
    state:()=>{
        return {
            isSetting:false,
            index:null,// 航点编号
            actionType: '', // 动作类型
            
            // takePhoto
            TPActionId:null,
            TPPayloadPositionIndex:0,// 相机位置索引
            TPFileSuffix: '', // 文件后缀
            TPPayloadLensIndex: [], // zoom: 存储变焦镜头拍摄照片 wide: 存储广角镜头拍摄照片 ir: 存储红外镜头拍摄照片 narrow_band: 存储窄带镜头拍摄照片 visable：可见光照片
            // 是否使用全局存储类型-demo未提供
            TPUseGlobalPayloadLensIndex: null, // 0使用，1不使用
            
            // startRecord
            SRActionId:null,
            SRPayloadPositionIndex:0,// 相机位置索引
            SRFileSuffix: '', // 文件后缀
            SRPayloadLensIndex: [], // zoom: 存储变焦镜头拍摄照片 wide: 存储广角镜头拍摄照片 ir: 存储红外镜头拍摄照片 narrow_band: 存储窄带镜头拍摄照片 visable：可见光照片
            // 是否使用全局存储类型-demo未提供
            SRUseGlobalPayloadLensIndex: null, // 0使用，1不使用
           
            // gimbleRotate
            actionId: null,
            payloadType: 'gimbalRotate',
            payloadPositionIndex: 0,
            gimbalHeadingYawBase: 'north', // 暂不修改
            gimbalRotateMode: 'absoluteAngle', // 暂不修改 absoluteAngle：绝对角度，相对于正北方的角度
            gimbalPitchRotateEnable: null, // 0不启用，1启用
            gimbalPitchRotateAngle: null, // 云台俯仰角度,不同云台可转动范围不同
            gimbalRollRotateEnable: null, // 0不启用，1启用
            gimbalRollRotateAngle: null, // 云台横滚角度,不同云台可转动范围不同
            gimbalYawRotateEnable: null, // 0不启用，1启用
            gimbalYawRotateAngle: null, // 云台偏航角度,不同云台可转动范围不同
            
            action:[],// 航点动作集合，一个航点的动作对象，index标识
            
            altitude:null,
            coordinates:[],// 航点的坐标，index标识
            baseInfo:[],// 航点的坐标高度基础信息集合，index标识
        }
    },
    actions:{
        saveActionGroup(){
            const takePhoto = {
                actionId: this.TPActionId,
                payloadPositionIndex:this.TPPayloadPositionIndex,
                fileSuffix: this.TPFileSuffix,
                payloadLensIndex: this.TPPayloadLensIndex,
                useGlobalPayloadLensIndex: this.TPUseGlobalPayloadLensIndex,
           }
            const startRecord = {
                actionId: this.SRActionId,
                payloadPositionIndex:this.SRPayloadPositionIndex,
                fileSuffix: this.SRFileSuffix,
                payloadLensIndex: this.SRPayloadLensIndex,
                useGlobalPayloadLensIndex: this.SRUseGlobalPayloadLensIndex,
            }
            const gimbleRotate = {
                actionId: this.actionId,
                payloadType: this.payloadType,
                payloadPositionIndex: this.payloadPositionIndex,
                gimbalHeadingYawBase: this.gimbalHeadingYawBase,
                gimbalRotateMode: this.gimbalRotateMode,
                gimbalPitchRotateEnable: this.gimbalPitchRotateEnable,
                gimbalPitchRotateAngle: this.gimbalPitchRotateAngle,
                gimbalRollRotateEnable: this.gimbalRollRotateEnable,
                gimbalRollRotateAngle: this.gimbalRollRotateAngle,
                gimbalYawRotateEnable: this.gimbalYawRotateEnable,
                gimbalYawRotateAngle: this.gimbalYawRotateAngle,
            }
            const actionGroupObject={
                pointIndex:this.index,
                takePhoto:takePhoto,
                startRecord:startRecord,
                gimbleRotate:gimbleRotate,
            }
            const existingActionIndex = this.action.findIndex(item => item.pointIndex === this.index);
            if (existingActionIndex !== -1) {
                this.action[existingActionIndex] =  actionGroupObject;
            } else {
                this.action.push(actionGroupObject);
            }
            localStorage.setItem('action', this.action)
        },
        saveBaseInfo(){
            const baseInfoObject = {
                index:this.index,
                pointIndex:this.index,
                actionType: this.actionType,
            }
              // 查找是否存在该index的航点，如果存在则更新，否则添加
              const existingBaseInfoIndex = this.baseInfo.findIndex(item => item.pointIndex === this.index);
              if (existingBaseInfoIndex !== -1) {
                  this.baseInfo[existingBaseInfoIndex] = baseInfoObject;
              } else {
                  this.baseInfo.push(baseInfoObject);
              }
  
              localStorage.setItem('baseInfo', JSON.stringify(this.baseInfo));
          }
        }
        // // 设置航高
        // setAltitude(altitude){
        //     this.altitude = altitude
        //     localStorage.setItem('altitude', this.altitude)
        // },
        // // 设置航点新经纬度
        // setNewPoint(newPoint,index){
        //     this.pointFromKmlList[index] = newPoint
        //     localStorage.setItem('pointFromKmlList', this.pointFromKmlList)
        // },
    }
);
export default useActionPanelStore;