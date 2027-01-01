import {defineStore} from 'pinia'
import { getPointList,insertPoint,getPointById,updatePoint,deletePointById,updatePointCoordinate,deletePointByCoordinate } from '@/api/postgresql/pointLineAPI'
import { createPointDataTemplate,updateCoordData} from "../../utils/routeModel/pointLine"
// 创建航点航线模式的仓库状态管理器
const useLineStore = defineStore('Line', {
    state: () => {
        return {
            // 基础状态
            is_edit: true, // 是否是编辑模式
            pointList: [], // 航点列表
            lineLength: 0, // 航线长度
            isClockWise: "", // 是否是顺时针
            longitude: 0, // 经度
            latitude: 0, // 纬度
            deleteId: NaN, // 删除的id
            showVirtualControlEdit: true,
            dockPoints:[], // 机场航线列表
    
            // 无人机配置
            droneType: "", // 无人机类型
            heightMode: "", // 高度模式
            velocity: 5, // 速度
            yawMode: "", // 航向模式
            yawValue: '', // 航点偏航模式
            recordPointCloud_payloadPositionIndex: '',
            recordPointCloud_recordPointCloudOperate: '',
            cameraPitchMode: "", // 相机俯仰角模式
            waypointType: "", // 航点类型
            finishAction: "", // 完成动作
            relativeStartHeight: 0, // 相对起飞高度
            takeOffMode: true, // 起飞模式
            globalTransitionalSpeed: 0, // 过度速度
            globalRTHHeight: 0, // 返航高度
            takeOffSecurityHeight: 0, // 安全起飞高度
            dronePayLoad: '', // 负载位置
            flyToWaylineMode: '', // 航点飞行模式
            waypointHeadingPathMode: '', // 飞行器偏航角转动方向
            globalWaypointTurnMode: '', // 全局航点转弯模式
            globalUseStraightLine: '', // 全局航段轨迹是否尽量贴合直线
            globalRouteHeight: 0, // 全局航线高度（相对起飞点高度）
            isUseGlobalHeight: false, // 是否使用全局航高
            isUseGlobalSpeed: false, // 是否使用全局速度
            isUseGlobalWaypointTurnMode: false, // 是否使用全局航点转弯模式
            isUseGlobalHeadingParam: false, // 是否使用全局航向参数
            gimbalPitchAngle: 0, // 云台俯仰角
            exitOnRCLost: '', // 失控是否继续执行航线
            lostAction: '', // 失控动作
            isUseCaliFlightEnable: false, // 是否开启标定飞行
            inclinedGimbalPitch: 0, // 云台俯仰角度（倾斜）
            inclinedFlightSpeed: 0, // 飞行航线速度（倾斜）
            shootType: '', // 拍照类型（等时间拍照/等间隔拍照）
            direction: 0, // 航线方向
            orthoLidarOverlapH: 0, // 正射雷达重叠率（水平）
            orthoLidarOverlapW: 0, // 正射雷达重叠率（垂直）
            orthoCameraOverlapH: 0, // 正射相机重叠率（水平）
            orthoCameraOverlapW: 0, // 正射相机重叠率（垂直）
            inclinedLidarOverlapH: 0, // 倾斜雷达重叠率（水平）
            inclinedLidarOverlapW: 0, // 倾斜雷达重叠率（垂直）
            inclinedCameraOverlapH: 0, // 倾斜相机重叠率（水平）
            inclinedCameraOverlapW: 0, // 倾斜相机重叠率（垂直）
            focusMode: '', // 负载对焦模式
            meteringMode: '', // 负载测光模式
            dewarpingEnable: 0, // 是否开启畸变矫正
            returnMode: '', // 激光雷达回波模式
            samplingRate: 0, // 负载采样率
            scanningMode: '', // 负载扫描模式
            modelColoringEnable: 0, // 真彩上色
            imageFormat: [], // 图片格式列表
            actionActuatorFunc: '', // 动作执行器功能（如单拍、录像等）
            payloadPositionOptions: [], // 负载位置选项
            singleLineEnable: 0, // 是否开启单航线飞行
            cuttingDistance: 0, // 每个子航带航线长度
            boundaryOptimEnable: 0, // 是否开启边缘优化
            leftExtend: 0, // 航带左侧外扩距离
            rightExtend: 0, // 航带右侧外扩距离
            includeCenterEnable: 0, // 是否包含中心线
            stripUseTemplateAltitude: 0, // 是否开启变高航带
            lineStringCoordinates: '', // 航点信息
            actionTriggerType: '', // 动作触发器类型
           
            payloadPositionIndex: '', // 负载位置索引
            actionTriggerParam: 0, // 动作触发参数
            fileSuffixInput: '', // 文件后缀输入
            photoDroneList: ['ir'], // 照片无人机列表
            isUseGlobalStorageType: 0, // 是否使用全局存储类型
            startRecord_payloadPositionIndex: '', // 开始录像负载位置索引
            startRecord_fileSuffixInput: '', // 开始录像文件后缀输入
            startRecord_photoDroneList: ['ir'], // 开始录像照片无人机列表
            startRecord_isUseGlobalStorageType: 0, // 开始录像是否使用全局存储类型
    
            stopRecord_payloadPositionIndex: '', // 停止录像负载位置索引
            stopRecord_photoDroneList: ['ir'], // 停止录像照片无人机列表
    
            focus_payloadPositionIndex: '', // 对焦负载位置索引
            focus_isPointFocus: 0, // 是否是点对焦
            focus_focusX: '', // 对焦X坐标
            focus_focusY: '', // 对焦Y坐标
            focus_focusRegionWidth: '', // 对焦区域宽度
            focus_focusRegionHeight: '', // 对焦区域高度
            focus_isInfiniteFocus: 0, // 是否是无限对焦
    
            zoom_payloadPositionIndex: '', // 变焦负载位置索引
            zoom_focalLength: '', // 变焦焦距
    
            customDirName_payloadPositionIndex: '', // 自定义目录负载位置索引
            customDirName_directoryName: '', // 自定义目录名称
    
            gimbalRotate_payloadPositionIndex: '', // 云台旋转负载位置索引
            gimbalRotate_gimbalHeadingYawBase: 'north', // 云台旋转偏航基准
            gimbalRotate_gimbalRotateMode: 'absoluteAngle', // 云台旋转模式
            gimbalRotate_gimbalPitchRotateEnable: false, // 云台俯仰角旋转是否启用
            gimbalRotate_gimbalPitchRotateAngle: '', // 云台俯仰角旋转角度
            gimbalRotate_gimbalRollRotateEnable: false, // 云台横滚角旋转是否启用
            gimbalRotate_gimbalRollRotateAngle: '', // 云台横滚角旋转角度
            gimbalRotate_gimbalYawRotateEnable: false, // 云台偏航角旋转是否启用
            gimbalRotate_gimbalYawRotateAngle: '', // 云台偏航角旋转角度
            gimbalRotate_gimbalRotateTimeEnable: false, // 云台旋转时间是否启用
            gimbalRotate_gimbalRotateTime: '', // 云台旋转时间
    
            rotateYaw_aircraftHeading: '', // 飞行器偏航角
            rotateYaw_aircraftPathMode: '', // 飞行器路径模式
    
            hover_hoverTime: '', // 悬停时间
    
            accurateShoot_gimbalPitchRotateAngle: '', // 精准拍摄云台俯仰角
            accurateShoot_gimbalYawRotateAngle: '', // 精准拍摄云台偏航角
            accurateShoot_focusX: '', // 精准拍摄对焦X坐标
            accurateShoot_focusY: '', // 精准拍摄对焦Y坐标
            accurateShoot_focusRegionWidth: '', // 精准拍摄对焦区域宽度
            accurateShoot_focusRegionHeight: '', // 精准拍摄对焦区域高度
            accurateShoot_focalLength: '', // 精准拍摄焦距
            accurateShoot_aircraftHeading: '', // 精准拍摄飞行器偏航角
            accurateShoot_accurateFrameValid: 0, // 精准拍摄帧是否有效
            accurateShoot_payloadPositionIndex: '', // 精准拍摄负载位置索引
            accurateShoot_payloadLensIndex: ['zoom'], // 精准拍摄负载镜头索引
            accurateShoot_useGlobalPayloadLensIndex: 0, // 精准拍摄是否使用全局负载镜头索引
            accurateShoot_targetAngle: '', // 精准拍摄目标角度
            accurateShoot_imageWidth: '', // 精准拍摄图像宽度
            accurateShoot_imageHeight: '', // 精准拍摄图像高度
            accurateShoot_AFPos: '', // 精准拍摄自动对焦位置
            accurateShoot_gimbalPort: '', // 精准拍摄云台端口
            accurateShoot_accurateCameraType: '', // 精准拍摄相机类型
            accurateShoot_accurateFilePath: '', // 精准拍摄文件路径
            accurateShoot_accurateFileMD5: '', // 精准拍摄文件MD5
            accurateShoot_accurateFileSize: '', // 精准拍摄文件大小
            accurateShoot_accurateFileSuffix: '', // 精准拍摄文件后缀
            accurateShoot_accurateCameraApertue: '', // 精准拍摄相机光圈
            accurateShoot_accurateCameraLuminance: '', // 精准拍摄相机亮度
            accurateShoot_accurateCameraShutterTime: '', // 精准拍摄相机快门时间
            accurateShoot_accurateCameraISO: '', // 精准拍摄相机ISO
    
            orientedShoot_gimbalPitchRotateAngle: '', // 定向拍摄云台俯仰角
            orientedShoot_gimbalYawRotateAngle: '', // 定向拍摄云台偏航角
            orientedShoot_focusX: '', // 定向拍摄对焦X坐标
            orientedShoot_focusY: '', // 定向拍摄对焦Y坐标
            orientedShoot_focusRegionWidth: '', // 定向拍摄对焦区域宽度
            orientedShoot_focusRegionHeight: '', // 定向拍摄对焦区域高度
            orientedShoot_focalLength: '', // 定向拍摄焦距
            orientedShoot_aircraftHeading: '', // 定向拍摄飞行器偏航角
            orientedShoot_accurateFrameValid: 0, // 定向拍摄帧是否有效
            orientedShoot_payloadPositionIndex: '', // 定向拍摄负载位置索引
            orientedShoot_payloadLensIndex: ['zoom'], // 定向拍摄负载镜头索引
            orientedShoot_useGlobalPayloadLensIndex: 0, // 定向拍摄是否使用全局负载镜头索引
            orientedShoot_targetAngle: '', // 定向拍摄目标角度
            orientedShoot_actionUUID: '', // 定向拍摄动作UUID
            orientedShoot_imageWidth: '', // 定向拍摄图像宽度
            orientedShoot_imageHeight: '', // 定向拍摄图像高度
            orientedShoot_AFPos: '', // 定向拍摄自动对焦位置
            orientedShoot_gimbalPort: '', // 定向拍摄云台端口
            orientedShoot_orientedCameraType: '', // 定向拍摄相机类型
            orientedShoot_orientedFilePath: '', // 定向拍摄文件路径
            orientedShoot_orientedFileMD5: '', // 定向拍摄文件MD5
            orientedShoot_orientedFileSize: '', // 定向拍摄文件大小
            orientedShoot_orientedFileSuffix: '', // 定向拍摄文件后缀
            orientedShoot_orientedCameraApertue: '', // 定向拍摄相机光圈
            orientedShoot_orientedCameraLuminance: '', // 定向拍摄相机亮度
            orientedShoot_orientedCameraShutterTime: '', // 定向拍摄相机快门时间
            orientedShoot_orientedCameraISO: '', // 定向拍摄相机ISO
            orientedShoot_orientedPhotoMode: '', // 定向拍摄照片模式
    
            gimbalEvenlyRotate_gimbalPitchRotateAngle: '', // 云台均匀旋转俯仰角
            gimbalEvenlyRotate_payloadPositionIndex: '', // 云台均匀旋转负载位置索引
    
            panoShot_payloadPositionIndex: '', // 全景拍摄负载位置索引
            panoShot_payloadLensIndex: ['zoom'], // 全景拍摄负载镜头索引
            panoShot_useGlobalPayloadLensIndex: 0, // 全景拍摄是否使用全局负载镜头索引
            panoShot_panoShotSubMode: 'panoShot_360', // 全景拍摄子模式
        };
    },

    actions: {
        async imitPointList() {
            let res = await getPointList()
            this.pointList = res.features.map(function(feature){
                return feature.geometry.coordinates
            })
            console.log('航点集合:', this.pointList)
            localStorage.setItem('pointList', this.pointList)
            return this.pointList   
        },
        // 获取id和经纬度
        async getPointListForDelete() {
            let res = await getPointList()
            let colletionForDelete = res.features.map(function(feature){
                return [feature.geometry.coordinates,feature.properties.id]
            })
            return colletionForDelete
        },
        // 切换编辑模式
        toggleEdit() {
            this.is_edit = !this.is_edit
            console.log('是否处于编辑模式:', this.is_edit)
            localStorage.setItem('is_edit', this.is_edit)
        },
        // 更新本地航点信息
        updatePiniaPointList(pointList) {
            this.pointList = pointList
            console.log('更新后的数组集合:', this.pointList)
            localStorage.setItem('pointList', this.pointList)
        },
        // 添加航点
        addPointToLocal(point) {
            this.pointList.push(point)
            console.log('添加后的数组集合:', this.pointList)
            localStorage.setItem('pointList', this.pointList)
            return this.pointList.length
        },
        addPointToPenultimate(point) {
            // 计算倒数第二个位置的索引
            const index = Math.max(0, this.pointList.length - 1);
            // 使用 splice 方法将点插入到倒数第二个位置
            this.pointList.splice(index, 0, point);
            console.log('插入到倒数第二个位置后的数组集合:', this.pointList);
            // 更新 localStorage 中的数据
            localStorage.setItem('pointList', this.pointList);
            return this.pointList.length;
        },
        async addPointToDB(id,point){
            console.log('单点添加数据库:', id, point)
            let newData = createPointDataTemplate(id, `POINT(${point})`)
            await insertPoint(newData)
        },
        async updatePointToDB(Array){
            let dataBase = Array.map(function(point){
                return `POINT(${point[0]} ${point[1]})`
            })
            console.log('数据库更新:', dataBase)
            for(let i=0;i<dataBase.length;i++){
                try {
                    const result = await updatePointCoordinate(updateCoordData(i, dataBase[i]));
                    console.log('更新结果:', result);
                } catch (error) {
                    console.error('更新数据时发生错误:', error)
                }
            }
        },
        // ________________________直接数据库操作____________________________
        // 添加航点
        async addPoint(pointData){
            await insertPoint(pointData)
        },
        // 删除航点-id
        async removePoint(){
            if(this.deleteId){
                console.log('删除id:',this.deleteId)
                await deletePointById(this.deleteId)
            }
            else{
                console.error('无效删除')
            }
        },
        // 删除航点-point
        async removePointByCoordinate(point){
            await deletePointByCoordinate(point)
        },
        // 更新航点
        async newPointData(data){
            await updatePoint(data)
            //eg:"POINT(115.8 28.72)"
        },
        // 查询航点-id
        async getIDPoint(id){
            await getPointById(id)
        }
    }
    
})
export default useLineStore