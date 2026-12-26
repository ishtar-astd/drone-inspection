package com.dji.sample.create_route.sametemplate;

import org.bouncycastle.util.StringList;
import org.dom4j.DocumentHelper;
import org.dom4j.Element;
import org.dom4j.Namespace;
import org.dom4j.QName;

public class sameTemplate {
    // 命名空间
    Namespace wpmlNamespace = new Namespace("wpml", "http://www.dji.com/wpmz/1.0.2");

// 机场和pilot2航线----------------------------------------------------
    // 无人机信息
    public static Element generateDroneInfo(Element missionConfig,Integer droneEnumValue,Integer droneSubEnumValue,Namespace wpmlNamespace){
        Element droneInfo = missionConfig.addElement("droneInfo");
         // 飞行器机型主类型，设置为对应 M30/M30T 的值 67
        droneInfo.addElement(new QName("droneEnumValue", wpmlNamespace)).addText(droneEnumValue.toString());
         // 具体设备型号，设置为 0
        droneInfo.addElement(new QName("droneSubEnumValue", wpmlNamespace)).addText(droneSubEnumValue.toString());

        return droneInfo;
    }   

    // 负载信息
    public static Element generatePayloadInfo(Element missionConfig,Integer payloadEnumValue,Integer payloadPositionIndex,Namespace wpmlNamespace){
        Element payloadInfo = missionConfig.addElement("payloadInfo");
        // 负载机型主类型
        payloadInfo.addElement(new QName("payloadEnumValue", wpmlNamespace)).addText(payloadEnumValue.toString());
        // 负载挂载位置，根据注释可以设置为不同的值，这里设置为 0（飞行器 1 号挂载位置，特定机型对应机身左前方，其它机型对应主云台）
        payloadInfo.addElement(new QName("payloadPositionIndex", wpmlNamespace)).addText(payloadPositionIndex.toString());
       
        return payloadInfo;
    }

    // 负载参数
    public static Element generatePayloadParam(Element Folder,Integer payloadPositionIndex,Boolean imageFormat, Namespace wpmlNamespace){
        Element payloadParam = Folder.addElement("payloadParam");
        // 负载挂载位置，0主云台
        payloadParam.addElement(new QName("payloadPositionIndex", wpmlNamespace)).addText(payloadPositionIndex.toString());
        // 图片格式列表
        /*wide：存储广角镜头照片
          zoom：存储变焦镜头照片
          ir：存储红外镜头照片
          narrow_band: 存储窄带镜头拍摄照片
          visable：可见光照片
          * 注：存储多个镜头照片，格式如“<wpml:imageFormat>wide,ir</wpml:imageFormat>” */
        payloadParam.addElement(new QName("imageFormat", wpmlNamespace)).addText(imageFormat.toString());
        return payloadParam;
    }

    // waypointHeadingParam 航点航向参数
    public static Element generateWaypointHeadingParam(Element Folder,String waypointHeadingMode,Double waypointHeadingAngle,String waypointPoiPoint,String waypointHeadingPathMode, Namespace wpmlNamespace){
        Element waypointHeadingParam = Folder.addElement("waypointHeadingParam");
        // 飞行器偏航角模式
        /*
        followWayline：沿航线方向。飞行器机头沿着航线方向飞至下一航点
        manually：手动控制。飞行器在飞至下一航点的过程中，用户可以手动控制飞行器机头朝向
        fixed：锁定当前偏航角。飞行器机头保持执行完航点动作后的飞行器偏航角飞至下一航点
        smoothTransition：自定义。通过“wpml:waypointHeadingAngle”给定某航点的目标偏航角，并在航段飞行过程中均匀过渡至下一航点的目标偏航角。
        towardPOI：朝向兴趣点
         */
        waypointHeadingParam.addElement(new QName("waypointHeadingMode", wpmlNamespace)).addText(waypointHeadingMode);
        
        if(waypointHeadingMode.equals("smoothTransition")){
            // 飞行器目标偏航角，单位：度
            waypointHeadingParam.addElement(new QName("waypointHeadingAngle", wpmlNamespace)).addText(waypointHeadingAngle.toString());
        }
        if(waypointHeadingMode.equals("towardPOI")){
            // 兴趣点名称,	数据格式为：纬度,经度,高度（为0）
            waypointHeadingParam.addElement(new QName("waypointPoiPoint", wpmlNamespace)).addText(waypointPoiPoint);
        }
        // 飞行器偏航角转动方向
        // clockwise：顺时针旋转飞行器偏航角,counterClockwise：逆时针旋转飞行器偏航角,followBadArc：沿最短路径旋转飞行器偏航角
         waypointHeadingParam.addElement(new QName("waypointHeadingPathMode", wpmlNamespace)).addText(waypointHeadingPathMode);

        return waypointHeadingParam;
    }

    // globalWaypointHeadingParam 全局航点航向参数，参数设置同上
    public static Element generateGlobalWaypointHeadingParam(Element Folder,String waypointHeadingMode,Double waypointHeadingAngle,String waypointPoiPoint,String waypointHeadingPathMode, Namespace wpmlNamespace){
        Element globalWaypointHeadingParam = Folder.addElement("globalWaypointHeadingParam");
        
                // 飞行器偏航角模式
        /*
        followWayline：沿航线方向。飞行器机头沿着航线方向飞至下一航点
        manually：手动控制。飞行器在飞至下一航点的过程中，用户可以手动控制飞行器机头朝向
        fixed：锁定当前偏航角。飞行器机头保持执行完航点动作后的飞行器偏航角飞至下一航点
        smoothTransition：自定义。通过“wpml:waypointHeadingAngle”给定某航点的目标偏航角，并在航段飞行过程中均匀过渡至下一航点的目标偏航角。
        towardPOI：朝向兴趣点
         */
        globalWaypointHeadingParam.addElement(new QName("waypointHeadingMode", wpmlNamespace)).addText(waypointHeadingMode);
        
        if(waypointHeadingMode.equals("smoothTransition")){
            // 飞行器目标偏航角，单位：度
            globalWaypointHeadingParam.addElement(new QName("waypointHeadingAngle", wpmlNamespace)).addText(waypointHeadingAngle.toString());
        }
        if(waypointHeadingMode.equals("towardPOI")){
            // 兴趣点名称,	数据格式为：纬度,经度,高度（为0）
            globalWaypointHeadingParam.addElement(new QName("waypointPoiPoint", wpmlNamespace)).addText(waypointPoiPoint);
        }
        // 飞行器偏航角转动方向
        // clockwise：顺时针旋转飞行器偏航角,counterClockwise：逆时针旋转飞行器偏航角,followBadArc：沿最短路径旋转飞行器偏航角
        globalWaypointHeadingParam.addElement(new QName("waypointHeadingPathMode", wpmlNamespace)).addText(waypointHeadingPathMode);

        return globalWaypointHeadingParam;
    }

    // waypointTurnParam 航点转向参数
    public static Element generateWaypointTurnParam(Element Placemark,String waypointTurnMode,Double waypointTurnDampingDist, Namespace wpmlNamespace){
        Element waypointTurnParam = Placemark.addElement("waypointTurnParam");

        // 航点类型（航点转弯模式
        /*coordinateTurn：协调转弯，不过点，提前转弯
        toPointAndStopWithDiscontinuityCurvature：直线飞行，飞行器到点停
        toPointAndStopWithContinuityCurvature：曲线飞行，飞行器到点停
        toPointAndPassWithContinuityCurvature：曲线飞行，飞行器过点不停
        注：DJI Pilot 2/司空 2 上“平滑过点，提前转弯”模式设置方法为：
        1）将wpml:waypointTurnMode设置为toPointAndPassWithContinuityCurvature
        2）将wpml:useStraightLine设置为1 */
        waypointTurnParam.addElement(new QName("waypointTurnMode", wpmlNamespace)).addText(waypointTurnMode);

        // 航点转弯截距
        /*(0, 航段最大长度]
        * 注：两航点间航段长度必需大于两航点转弯截距之和。此元素定义了飞行器在距离该航点若干米前，提前多少距离转弯。 */
        waypointTurnParam.addElement(new QName("waypointTurnDampingDist", wpmlNamespace)).addText(waypointTurnDampingDist.toString());
        return waypointTurnParam;
    }

    // actionGroup 行为组
    public static Element generateActionGroup(Element placemark,Integer actionGroupId,Integer actionGroupStartIndex,Integer actionGroupEndIndex,String actionGroupMode,Namespace wpmlNamespace){
    // public static Element generateActionGroup(Element placemark,Element actionTrigger,Element action,Integer actionGroupId,Integer actionGroupStartIndex,Integer actionGroupEndIndex,String actionGroupMode,Namespace wpmlNamespace){
        Element actionGroup = placemark.addElement("actionGroup");

        // 动作组id,唯一，从0递增，	[0, 65535]
        actionGroup.addElement(new QName("actionGroupId", wpmlNamespace)).addText(actionGroupId.toString());

        // 动作组开始生效的航点,[0, 65535]
        actionGroup.addElement(new QName("actionGroupStartIndex", wpmlNamespace)).addText(actionGroupStartIndex.toString());

        // 动作组结束生效的航点,需保持开始与结束的航点一致，[0, 65535]，大于等于“actionGroupStartIndex”
        actionGroup.addElement(new QName("actionGroupEndIndex", wpmlNamespace)).addText(actionGroupEndIndex.toString());

        // 动作执行模式，sequence：串行执行。即动作组内的动作依次按顺序执行。
        actionGroup.addElement(new QName("actionGroupMode", wpmlNamespace)).addText(actionGroupMode);

        // // 动作组触发器
        // actionGroup.addElement(new QName("actionTrigger", wpmlNamespace)).addText(actionTrigger.asXML());
        // actionGroup.addElement(new QName("action", wpmlNamespace)).addText(action.asXML());

        return actionGroup;
    }

    // actionTrigger 行为触发事件,动作组触发器
    public static Element generateActionTrigger(Element actionGroup,String actionTriggerType,Double actionTriggerParam,Namespace wpmlNamespace){
        Element actionTrigger = actionGroup.addElement("actionTrigger");

        // 动作触发器类型
        /*
         * reachPoint：到达航点时执行
        betweenAdjacentPoints：航段触发，均匀转云台
        multipleTiming：等时触发
        multipleDistance：等距触发
        * 注：“betweenAdjacentPoints”需配合动作"gimbalEvenlyRotate"使用，“multipleTiming” 配合动作 “takePhoto” 即可实现等时间隔拍照，“multipleDistance” 配合动作 “takePhoto” 即可实现等距离间隔拍照。
         */
        actionTrigger.addElement(new QName("actionTriggerType", wpmlNamespace)).addText(actionTriggerType);

        // 动作触发器参数
        // 注：当“actionTriggerType”为“multipleTiming”时，该元素表示间隔时间，单位是s。当“actionTriggerType”为“multipleDistance”时，该元素表示间隔距离，单位是// 
        actionTrigger.addElement(new QName("actionTriggerParam", wpmlNamespace)).addText(actionTriggerParam.toString());
        return actionTrigger;
    }

    // action 行为,动作列表
    public static Element generateAction(Element actionGroup,Integer actionId,String actionActuatorFunc,Namespace wpmlNamespace){
        // public static Element generateAction(Element actionGroup,Element actionActuatorFuncParam,Integer actionId,String actionActuatorFunc,Namespace wpmlNamespace){
        Element action = actionGroup.addElement("action");
        
        // 动作id,唯一，从0递增，[0, 65535]
        action.addElement(new QName("actionId", wpmlNamespace)).addText(actionId.toString());
       
        // 动作类型
        /*
         * takePhoto：单拍
        startRecord：开始录像
        stopRecord：结束录像
        focus：对焦
        zoom：变焦
        customDirName：创建新文件夹
        gimbalRotate：旋转云台
        rotateYaw：飞行器偏航
        hover：悬停等待
        gimbalEvenlyRotate：航段间均匀转动云台pitch角
        panoShot：全景拍照动作（支持M30/M30T、M3D/M3TD）
        recordPointCloud：点云录制操作
         */
        // 动作类型
        action.addElement(new QName("actionActuatorFunc", wpmlNamespace)).addText(actionActuatorFunc);

        // // 动作参数
        // action.addElement(new QName("actionActuatorFuncParam", wpmlNamespace)).addText(actionActuatorFuncParam.asXML());

        return action;
    }

    // actionActuatorFuncParam 行为执行器功能参数，拍摄参数
    public static Element generateActionActuatorFuncParam(Element action,Integer deviceID ,Integer payloadPositionIndex,String fileSuffix,StringList payloadLensIndex,Boolean useGlobalPayloadLensIndex, Namespace wpmlNamespace){
        Element actionActuatorFuncParam = action.addElement("actionActuatorFuncParam");
       
        // 负载挂载位置，0主云台
        actionActuatorFuncParam.addElement(new QName("payloadPositionIndex", wpmlNamespace)).addText(payloadPositionIndex.toString());

        // 拍摄照片文件后缀
        actionActuatorFuncParam.addElement(new QName("fileSuffix", wpmlNamespace)).addText(fileSuffix);

        // 拍摄照片存储类型,zoom: 存储变焦镜头拍摄照片
        // wide: 存储广角镜头拍摄照片
        // ir: 存储红外镜头拍摄照片
        // narrow_band: 存储窄带镜头拍摄照片
        // visable：可见光照片
        // 注：存储多个镜头照片，格式如“<wpml:payloadLensIndex>wide,ir,narrow_band</wpml:payloadLensIndex>”表示同时使用广角、红外和窄带镜头
       
        // 机场添加该xml节点,M3M/M3E/M3T机型ID为77，M3D/M3TD 机型ID为91
        if(deviceID == 91){
            actionActuatorFuncParam.addElement(new QName("payloadLensIndex", wpmlNamespace)).addText(payloadLensIndex.toString());
        }

        // 是否使用全局存储类型,0/false：不使用  1/true：使用
        actionActuatorFuncParam.addElement(new QName("useGlobalPayloadLensIndex", wpmlNamespace)).addText(useGlobalPayloadLensIndex.toString());

         return actionActuatorFuncParam;
    }

    // startRecord
    public static Element generateStartRecord(Element action,Integer deviceID,Integer payloadPositionIndex,String fileSuffix,StringList payloadLensIndex,Boolean useGlobalPayloadLensIndex, Namespace wpmlNamespace){
        Element startRecord = action.addElement("startRecord");

        // 负载挂载位置，0主云台
        startRecord.addElement(new QName("payloadPositionIndex", wpmlNamespace)).addText(payloadPositionIndex.toString());

        // 拍摄照片文件后缀
        startRecord.addElement(new QName("fileSuffix", wpmlNamespace)).addText(fileSuffix);

        // 拍摄照片存储类型,zoom: 存储变焦镜头拍摄照片
        // wide: 存储广角镜头拍摄照片
        // ir: 存储红外镜头拍摄照片
        // narrow_band: 存储窄带镜头拍摄照片
        // visable：可见光照片
        // 注：存储多个镜头照片，格式如“<wpml:payloadLensIndex>wide,ir,narrow_band</wpml:payloadLensIndex>”表示同时使用广角、红外和窄带镜头
        
        // 机场添加该xml节点,M3M/M3E/M3T机型ID为77，M3D/M3TD 机型ID为91
        if(deviceID == 91){
            startRecord.addElement(new QName("payloadLensIndex", wpmlNamespace)).addText(payloadLensIndex.toString());
        }

        // 是否使用全局存储类型,0：不使用 1：使用
        startRecord.addElement(new QName("useGlobalPayloadLensIndex", wpmlNamespace)).addText(useGlobalPayloadLensIndex.toString());


        return startRecord;
    }

    // stopRecord   
    public static Element generateStopRecord(Element action,Integer payloadPositionIndex, Namespace wpmlNamespace){
        Element stopRecord = action.addElement("stopRecord");

        // 负载挂载位置，0主云台
        stopRecord.addElement(new QName("payloadPositionIndex", wpmlNamespace)).addText(payloadPositionIndex.toString());

        return stopRecord;
    }

    // focus
    public static Element generateFocus(Element action,Integer payloadPositionIndex,Boolean isPointFocus,Double focusX,Double focusY,Double focusRegionWidth,Double focusRegionHeight,Boolean isInfiniteFocus,Namespace wpmlNamespace){
        Element focus = action.addElement("focus");

        // 负载挂载位置，0主云台
        focus.addElement(new QName("payloadPositionIndex", wpmlNamespace)).addText(payloadPositionIndex.toString());

        // 是否点对焦,0：区域对焦 1：点对焦	
        focus.addElement(new QName("isPointFocus", wpmlNamespace)).addText(isPointFocus.toString());

        // 对焦点位置[0, 1],0最左，1最右
        focus.addElement(new QName("focusX", wpmlNamespace)).addText(focusX.toString());

        // 对焦点位置[0, 1],0最上，1最下
        focus.addElement(new QName("focusY", wpmlNamespace)).addText(focusY.toString());

        // 对焦区域宽度比[0, 1]，对焦区域大小占画面整体的比例，此为宽度比
        focus.addElement(new QName("focusRegionWidth", wpmlNamespace)).addText(focusRegionWidth.toString());

        // 对焦区域高度比[0, 1]，对焦区域大小占画面整体的比例，此为高度比
        focus.addElement(new QName("focusRegionHeight", wpmlNamespace)).addText(focusRegionHeight.toString());

        // 是否无限对焦,0：不是 1：是
        focus.addElement(new QName("isInfiniteFocus", wpmlNamespace)).addText(isInfiniteFocus.toString());
        
        return focus;
    }

    // zoom
    public static Element generateZoom(Element action,Integer payloadPositionIndex,Double focalLength,Namespace wpmlNamespace){
        Element zoom = action.addElement("zoom");

        // 负载挂载位置，0主云台
        zoom.addElement(new QName("payloadPositionIndex", wpmlNamespace)).addText(payloadPositionIndex.toString());

        // 焦距，单位：mm
        zoom.addElement(new QName("focalLength", wpmlNamespace)).addText(focalLength.toString());

        return zoom;
    }

    // customDirName
    public static Element generateCustomDirName(Element action,Integer payloadPositionIndex,String dirName,Namespace wpmlNamespace){
        Element customDirName = action.addElement("customDirName");

        // 负载挂载位置，0主云台
        customDirName.addElement(new QName("payloadPositionIndex", wpmlNamespace)).addText(payloadPositionIndex.toString());

        // 文件夹名称
        customDirName.addElement(new QName("dirName", wpmlNamespace)).addText(dirName);

        return customDirName;
    }

    // gimbalRotate
    public static Element generateGimbalRotate(Element action,Integer payloadPositionIndex,String gimbalHeadingYawBase,String gimbalRotateMode,Boolean gimbalPitchRotateEnable,Double gimbalPitchRotateAngle,Boolean gimbalRollRotateEnable,Double gimbalRollRotateAngle,Boolean gimbalYawRotateEnable,Double gimbalYawRotateAngle,Boolean gimbalRotateTimeEnable,Double gimbalRotateTime, Namespace wpmlNamespace){
        Element gimbalRotate = action.addElement("gimbalRotate");

        // 负载挂载位置，0主云台
        gimbalRotate.addElement(new QName("payloadPositionIndex", wpmlNamespace)).addText(payloadPositionIndex.toString());

        // 云台偏航角转动坐标系,north：相对地理北
        gimbalRotate.addElement(new QName("gimbalHeadingYawBase", wpmlNamespace)).addText(gimbalHeadingYawBase);

        // 云台转动模式,absoluteAngle：绝对角度，相对于正北方的角度
        gimbalRotate.addElement(new QName("gimbalRotateMode", wpmlNamespace)).addText(gimbalRotateMode);

        // 是否使能云台Pitch转动,0：不使能 1：使能
        gimbalRotate.addElement(new QName("gimbalPitchRotateEnable", wpmlNamespace)).addText(gimbalPitchRotateEnable.toString());

        // 云台Pitch转动角度,不同的负载对应的角度范围不同，单位：度
        gimbalRotate.addElement(new QName("gimbalPitchRotateAngle", wpmlNamespace)).addText(gimbalPitchRotateAngle.toString());

        // 是否使能云台Roll转动,0：不使能 1：使能
        gimbalRotate.addElement(new QName("gimbalRollRotateEnable", wpmlNamespace)).addText(gimbalRollRotateEnable.toString());

        // 云台Roll转动角度,不同的负载对应的角度范围不同，单位：度
        gimbalRotate.addElement(new QName("gimbalRollRotateAngle", wpmlNamespace)).addText(gimbalRollRotateAngle.toString());

        // 是否使能云台Yaw转动,0：不使能 1：使能
        gimbalRotate.addElement(new QName("gimbalYawRotateEnable", wpmlNamespace)).addText(gimbalYawRotateEnable.toString());

        // 云台Yaw转动角度,不同的负载对应的角度范围不同，单位：度
        gimbalRotate.addElement(new QName("gimbalYawRotateAngle", wpmlNamespace)).addText(gimbalYawRotateAngle.toString());

        // 是否使能云台转动时间,0：不使能 1：使能
        gimbalRotate.addElement(new QName("gimbalRotateTimeEnable", wpmlNamespace)).addText(gimbalRotateTimeEnable.toString());

        // 云台转动时间,单位：s
        gimbalRotate.addElement(new QName("gimbalRotateTime", wpmlNamespace)).addText(gimbalRotateTime.toString());

        return gimbalRotate;
    }

    // gimbalEvenlyRotate，动作为航段间均匀转动云台pitch角，其触发器类型必须为“betweenAdjacentPoints”。
    public static Element generateGimbalEvenlyRotate(Element action,Double gimbalPitchRotateAngle,Integer payloadPositionIndex, Namespace wpmlNamespace){
        Element gimbalEvenlyRotate = action.addElement("gimbalEvenlyRotate");
        
        // 云台Pitch转动角度,不同的负载对应的角度范围不同，单位：度
        gimbalEvenlyRotate.addElement(new QName("gimbalPitchRotateAngle", wpmlNamespace)).addText(gimbalPitchRotateAngle.toString());

        // 负载挂载位置，0主云台
        gimbalEvenlyRotate.addElement(new QName("payloadPositionIndex", wpmlNamespace)).addText(payloadPositionIndex.toString());

        return gimbalEvenlyRotate;
    }

    // rotateYaw
    public static Element generateRotateYaw(Element action,Double aircraftHeading,String aircraftPathMode, Namespace wpmlNamespace){
        Element rotateYaw = action.addElement("rotateYaw");

        // 飞行器目标偏航角（相对于地理北）,[-180, 180]
        // 90°为正东方向，-90°为正西方向，-180°/180°为正南方向。
        rotateYaw.addElement(new QName("aircraftHeading", wpmlNamespace)).addText(aircraftHeading.toString());

        // 飞行器偏航角转动模式,clockwise：顺时针旋转飞行器偏航角,counterClockwise：逆时针旋转飞行器偏航角,followBadArc：沿最短路径旋转飞行器偏航角
        rotateYaw.addElement(new QName("aircraftPathMode", wpmlNamespace)).addText(aircraftPathMode);

        return rotateYaw;
    }

    // hover
    public static Element generateHover(Element action,Double hoverTime, Namespace wpmlNamespace){
        Element hover = action.addElement("hover");

        // 悬停时间,单位：s
        if (hoverTime != null && hoverTime > 0) {
            hover.addElement(new QName("hoverTime", wpmlNamespace)).addText(hoverTime.toString());  
        }

        return hover;
    }

    // orientedShoot,无M3M
    public static Element generateOrientedShoot(Element action,Double gimbalPitchRotateAngle,Double gimbalYawRotateAngle,Integer focusX,Integer focusY,Integer focusRegionWidth,Integer focusRegionHeight,Double focalLength,Double aircraftHeading,Boolean accurateFrameValid,Integer payloadPositionIndex,Integer payloadLensIndex,Boolean useGlobalPayloadLensIndex,Double targetAngle,String actionUUID,Integer imageWidth,Integer imageHeight,Integer AFPos,Integer gimbalPort,Integer orientedCameraType,String orientedFilePath,String orientedFileMD5,Integer orientedFileSize,String orientedFileSuffix,Integer orientedCameraApertue,Integer orientedCameraLuminance,Double orientedCameraShutterTime,Integer orientedCameraISO,String orientedPhotoMode, Namespace wpmlNamespace){
        Element orientedShoot = action.addElement("orientedShoot");

        // 云台Pitch转动角度,M3E/M3T：[-90, 35],M3D/M3TD：[-90, 30]，单位：度
        orientedShoot.addElement(new QName("gimbalPitchRotateAngle", wpmlNamespace)).addText(gimbalPitchRotateAngle.toString());

        // 云台Yaw转动角度,[-180, 180]，单位：度,M3E/M3T，M3D/M3TD 机型 wpml:gimbalYawRotateAngle 与 wpml:aircraftHeading 需保持一致
        orientedShoot.addElement(new QName("gimbalYawRotateAngle", wpmlNamespace)).addText(gimbalYawRotateAngle.toString());

        // 目标选中框中心水平坐标,px,（0,960）,照片左上角为坐标原点，水平方向为X轴，竖直方向为Y轴
        orientedShoot.addElement(new QName("focusX", wpmlNamespace)).addText(focusX.toString());

        // 目标选中框中心竖直坐标,px,（0,720）,照片左上角为坐标原点，水平方向为X轴，竖直方向为Y轴
        orientedShoot.addElement(new QName("focusY", wpmlNamespace)).addText(focusY.toString());

        // 目标选中框宽度,px,（0,960)
        orientedShoot.addElement(new QName("focusRegionWidth", wpmlNamespace)).addText(focusRegionWidth.toString());

        // 目标选中框高度,px,（0,720）
        orientedShoot.addElement(new QName("focusRegionHeight", wpmlNamespace)).addText(focusRegionHeight.toString());

        // 焦距，单位：mm,>0
        if(focalLength != null && focalLength > 0){
            orientedShoot.addElement(new QName("focalLength", wpmlNamespace)).addText(focalLength.toString());
        }

        // 飞行器目标偏航角（相对于地理北）,[-180, 180],M3E/M3T，M3D/M3TD 机型 wpml:gimbalYawRotateAngle 与 wpml:aircraftHeading 需保持一致
        orientedShoot.addElement(new QName("aircraftHeading", wpmlNamespace)).addText(aircraftHeading.toString());

        // 是否框选精准复拍目标,1: 已框选目标物,0: 未框选目标物
        // 该值设置为1，复拍时飞行器会自主寻找目标进行拍摄。
        // 该值设置为0，复拍时飞行器只会按照飞行器姿态和负载姿态进行动作重复，不会自主寻找目标
        orientedShoot.addElement(new QName("accurateFrameValid", wpmlNamespace)).addText(accurateFrameValid.toString());

        // 负载挂载位置，0主云台
        orientedShoot.addElement(new QName("payloadPositionIndex", wpmlNamespace)).addText(payloadPositionIndex.toString());

        // 拍摄照片存储类型,zoom: 存储变焦镜头拍摄照片
        // wide: 存储广角镜头拍摄照片
        // ir: 存储红外镜头拍摄照片
        // visable：可见光照片
        // 注：存储多个镜头照片，格式如“<wpml:payloadLensIndex>wide,ir,narrow_band</wpml:payloadLensIndex>”表示同时使用广角、红外和窄带镜头
        orientedShoot.addElement(new QName("payloadLensIndex", wpmlNamespace)).addText(payloadLensIndex.toString());

        // 是否使用全局存储类型,0：不使用 1：使用
        orientedShoot.addElement(new QName("useGlobalPayloadLensIndex", wpmlNamespace)).addText(useGlobalPayloadLensIndex.toString());

        // 目标框角度,[0, 360],目标框的旋转角度(以Y轴为基准，顺时针旋转)
        orientedShoot.addElement(new QName("targetAngle", wpmlNamespace)).addText(targetAngle.toString());

        // 动作唯一标识,拍照时，该值将被写入照片文件中，用于关联动作和照片文件
        orientedShoot.addElement(new QName("actionUUID", wpmlNamespace)).addText(actionUUID);

        // 照片宽度,px,960
        orientedShoot.addElement(new QName("imageWidth", wpmlNamespace)).addText(imageWidth.toString());

        // 照片高度,px,720
        orientedShoot.addElement(new QName("imageHeight", wpmlNamespace)).addText(imageHeight.toString());

        // AF电机位置
        orientedShoot.addElement(new QName("AFPos", wpmlNamespace)).addText(AFPos.toString());

        // 云台端口,拍摄照片的相机安装位置
        orientedShoot.addElement(new QName("gimbalPort", wpmlNamespace)).addText(gimbalPort.toString());

        // 相机类型,66（机型：Mavic 3E 相机）,67（机型：Mavic 3T 相机）,80（机型：Matrice 3D 相机）,81（机型：Matrice 3TD 相机）
        orientedShoot.addElement(new QName("orientedCameraType", wpmlNamespace)).addText(orientedCameraType.toString());

        // 照片文件路径?照片文件名
        orientedShoot.addElement(new QName("orientedFilePath", wpmlNamespace)).addText(orientedFilePath);

        // 照片文件MD5值
        orientedShoot.addElement(new QName("orientedFileMD5", wpmlNamespace)).addText(orientedFileMD5);

        // 照片文件大小,单位：Byte
        orientedShoot.addElement(new QName("orientedFileSize", wpmlNamespace)).addText(orientedFileSize.toString());

        // 为生成媒体文件命名时将额外附带该后缀。
        orientedShoot.addElement(new QName("orientedFileSuffix", wpmlNamespace)).addText(orientedFileSuffix);
        
        // 相机光圈,单位：f,为真实光圈x100
        orientedShoot.addElement(new QName("orientedCameraApertue", wpmlNamespace)).addText(orientedCameraApertue.toString());

        // 环境亮度
        orientedShoot.addElement(new QName("orientedCameraLuminance", wpmlNamespace)).addText(orientedCameraLuminance.toString());

        // 快门时间,单位：s
        orientedShoot.addElement(new QName("orientedCameraShutterTime", wpmlNamespace)).addText(orientedCameraShutterTime.toString());

        // ISO值
        orientedShoot.addElement(new QName("orientedCameraISO", wpmlNamespace)).addText(orientedCameraISO.toString());

        // 拍照模式,	normalPhoto: 普通拍照,lowLightSmartShooting：低光智能拍照
        orientedShoot.addElement(new QName("orientedPhotoMode", wpmlNamespace)).addText(orientedPhotoMode);
        
        return orientedShoot;
    }
    //  机场航线----------------------------------------------------
    // autoRerouteInfo 自动重规划信息，航线模式
    public static Element generateAutoRerouteInfo(Element missionConfig,Boolean missionAutoRerouteMode,Boolean transitionalAutoRerouteMode,Namespace wpmlNamespace){
        Element autoRerouteInfo = missionConfig.addElement("autoRerouteInfo");
       
        // 任务航线绕行模式,0：不开启 1：开启
        autoRerouteInfo.addElement(new QName("missionAutoRerouteMode", wpmlNamespace)).addText(missionAutoRerouteMode.toString());

        // 过渡航线绕行模式,0：不开启 1：开启
        autoRerouteInfo.addElement(new QName("transitionalAutoRerouteMode", wpmlNamespace)).addText(transitionalAutoRerouteMode.toString());

        return autoRerouteInfo;
    }

    public static Element generatePlacemarkDock(Element folder,Boolean isRisky,Double longitude ,Double latitude,Integer index,Boolean useGlobalHeight,Double ellipsoidHeight,Double height,Boolean useGlobalSpeed,Double waypointSpeed,Boolean useGlobalHeadingParam,String waypointHeadingParam,Boolean useGlobalTurnParam,String waypointTurnParam,Boolean useStraightLine,Double gimbalPitchAngle,Namespace wpmlNamespace){
        Element placemark = folder.addElement("Placemark");
        //  经度,纬度,[-180,180],[-90,90]
        Element point = placemark.addElement("Point");
        point.addElement(new QName("coordinates")).addText(longitude.toString() + "," + latitude.toString());

        // 是否是危险点
        placemark.addElement(new QName("isRisky", wpmlNamespace)).addText(isRisky.toString());
        // 航点索引,唯一，从0递增，[0, 65535]
        placemark.addElement(new QName("index", wpmlNamespace)).addText(index.toString());

        // 是否使用全局高度,0/false：不使用 1/true：使用
        placemark.addElement(new QName("useGlobalHeight", wpmlNamespace)).addText(useGlobalHeight.toString());

        //航点高度（WGS84椭球高度）,该元素与“wpml:height”配合使用，二者是同一位置不同高程参考平面的表达。
        if(useGlobalHeight == false){
            placemark.addElement(new QName("ellipsoidHeight", wpmlNamespace)).addText(ellipsoidHeight.toString());
        }
        
        // 航点高度（EGM96海拔高度/相对起飞点高度/AGL相对地面高度
        if(useGlobalHeight == false){
            placemark.addElement(new QName("height", wpmlNamespace)).addText(height.toString());
        }

        // 是否使用全局飞行速度
        placemark.addElement(new QName("useGlobalSpeed", wpmlNamespace)).addText(useGlobalSpeed.toString());

        // 航点飞行速度,单位：m/s,[1,15]
        if(useGlobalSpeed == false){
            placemark.addElement(new QName("waypointSpeed", wpmlNamespace)).addText(waypointSpeed.toString());
        }

        // 是否使用全局偏航角模式参数
        placemark.addElement(new QName("useGlobalHeadingParam", wpmlNamespace)).addText(waypointHeadingParam.toString());

        // 偏航角模式参数
        if(useGlobalHeadingParam == false){
            // 偏航角模式参数
            placemark.addElement(new QName("waypointHeadingParam", wpmlNamespace)).addText(waypointHeadingParam);
        }

        // 是否使用全局航点类型（全局航点转弯模式）
        placemark.addElement(new QName("useGlobalTurnParam", wpmlNamespace)).addText(useGlobalTurnParam.toString());

        // 航点类型（航点转弯模式）	
        if(useGlobalTurnParam == false){
            placemark.addElement(new QName("waypointTurnParam", wpmlNamespace)).addText(waypointTurnParam);
        }

        // 该航段是否贴合直线
        // 0/false：航段轨迹全程为曲线 1/true：航段轨迹尽量贴合两点连线
        // 当且仅当“wpml:waypointTurnParam”内"waypointTurnMode"被设置为“toPointAndStopWithContinuityCurvature”或“toPointAndPassWithContinuityCurvature”时必需。如果此元素被设置，则局部定义会覆盖全局定义。
        placemark.addElement(new QName("useStraightLine", wpmlNamespace)).addText(useStraightLine.toString());

        // // 云台俯仰角,单位：度,对应机型云台可转动范围
        // if (gimbalPitchMode == "usePointSetting") {
        //     placemark.addElement(new QName("gimbalPitchAngle", wpmlNamespace)).addText(gimbalPitchAngle.toString());
        // }
        
        return placemark;
    }
    // 重复生成要素/航线模板（包括pilot与dock）---------------------------------------------------
    public static Element generatePlacemarkPilot(Element folder,Double longitude ,Double latitude,Integer index,Boolean useGlobalHeight,Double ellipsoidHeight,Double height,Boolean useGlobalSpeed,Double waypointSpeed,Boolean useGlobalHeadingParam,String waypointHeadingParam,Boolean useGlobalTurnParam,String waypointTurnParam,Boolean useStraightLine,Double gimbalPitchAngle,Namespace wpmlNamespace){
        Element placemark = folder.addElement("Placemark");
        //  经度,纬度,[-180,180],[-90,90]
        Element point = placemark.addElement("Point");
        point.addElement(new QName("coordinates")).addText(longitude.toString() + "," + latitude.toString());

        // 航点索引,唯一，从0递增，[0, 65535]
        placemark.addElement(new QName("index", wpmlNamespace)).addText(index.toString());

        // 是否使用全局高度,0/false：不使用 1/true：使用
        placemark.addElement(new QName("useGlobalHeight", wpmlNamespace)).addText(useGlobalHeight.toString());

        //航点高度（WGS84椭球高度）,该元素与“wpml:height”配合使用，二者是同一位置不同高程参考平面的表达。
        if(useGlobalHeight == false){
            placemark.addElement(new QName("ellipsoidHeight", wpmlNamespace)).addText(ellipsoidHeight.toString());
        }
        
        // 航点高度（EGM96海拔高度/相对起飞点高度/AGL相对地面高度
        if(useGlobalHeight == false){
            placemark.addElement(new QName("height", wpmlNamespace)).addText(height.toString());
        }

        // 是否使用全局飞行速度
        placemark.addElement(new QName("useGlobalSpeed", wpmlNamespace)).addText(useGlobalSpeed.toString());

        // 航点飞行速度,单位：m/s,[1,15]
        if(useGlobalSpeed == false){
            placemark.addElement(new QName("waypointSpeed", wpmlNamespace)).addText(waypointSpeed.toString());
        }

        // 是否使用全局偏航角模式参数
        placemark.addElement(new QName("useGlobalHeadingParam", wpmlNamespace)).addText(waypointHeadingParam.toString());

        // 偏航角模式参数
        if(useGlobalHeadingParam == false){
            // 偏航角模式参数
            placemark.addElement(new QName("waypointHeadingParam", wpmlNamespace)).addText(waypointHeadingParam);
        }

        // 是否使用全局航点类型（全局航点转弯模式）
        placemark.addElement(new QName("useGlobalTurnParam", wpmlNamespace)).addText(useGlobalTurnParam.toString());

        // 航点类型（航点转弯模式）	
        if(useGlobalTurnParam == false){
            placemark.addElement(new QName("waypointTurnParam", wpmlNamespace)).addText(waypointTurnParam);
        }

        // 该航段是否贴合直线
        // 0/false：航段轨迹全程为曲线 1/true：航段轨迹尽量贴合两点连线
        // 当且仅当“wpml:waypointTurnParam”内"waypointTurnMode"被设置为“toPointAndStopWithContinuityCurvature”或“toPointAndPassWithContinuityCurvature”时必需。如果此元素被设置，则局部定义会覆盖全局定义。
        placemark.addElement(new QName("useStraightLine", wpmlNamespace)).addText(useStraightLine.toString());

        // // 云台俯仰角,单位：度,对应机型云台可转动范围
        // if (gimbalPitchMode == "usePointSetting") {
        //     placemark.addElement(new QName("gimbalPitchAngle", wpmlNamespace)).addText(gimbalPitchAngle.toString());
        // }
        
        return placemark;
    }

    // 建图航拍模板元素
    public static Element generateMapping2d(Element Placemark,Boolean elevationOptimizeEnable,String shootType,Integer direction,Integer margin,Double ellipsoidHeight,Double height,Boolean facadeWaylineEnable,String gimbalPitchMode,Double gimbalPitchAngle,Namespace wpmlNamespace){
        // 是否开启高程优化,0/false：不开启 1/true：开启,飞行器会在航线执行完毕后，飞向测区中心采集一组倾斜照片，优化高程精度。
        Placemark.addElement(new QName("elevationOptimizeEnable", wpmlNamespace)).addText(elevationOptimizeEnable.toString());

        // 拍照模式（定时或定距）,	time：等时间拍照,distance：等间隔拍照
        // 建议使用“time”等时间拍照。在template.kml文件中定义“拍照模式”、“重叠率”和“飞行速度”，计算后得出间隔时间或间隔距离距离写入waylines.wpml中。
        Placemark.addElement(new QName("shootType", wpmlNamespace)).addText(shootType);

        // 航线方向，【0, 360】，单位：度
        Placemark.addElement(new QName("direction", wpmlNamespace)).addText(direction.toString());

        // 测区外扩距离,单位：m
        Placemark.addElement(new QName("margin", wpmlNamespace)).addText(margin.toString());

        // 全局航线高度（椭球高）
        // 如果 wpml:height 选用相对起飞点高度，则 wpml:ellipsoidHeight 和 wpml:height 相同；如果 wpml:height 选用 EGM96 海拔高度或 AGL 相对地面高度，则 wpml:ellipsoidHeight 由 wpml:height 做相应转换得到。
        Placemark.addElement(new QName("ellipsoidHeight", wpmlNamespace)).addText(ellipsoidHeight.toString());

        // 全局航线高度（EGM96海拔高度/相对起飞点高度/AGL相对地面高度）
        Placemark.addElement(new QName("height", wpmlNamespace)).addText(height.toString());

        // 是否开启斜立面，0/false,该元素与 ”LinearRing“ 配合使用，开启后将按照椭球该读取其中的高度值
        Placemark.addElement(new QName("facadeWaylineEnable", wpmlNamespace)).addText(facadeWaylineEnable.toString());
        
        // 测区多边形
        if(facadeWaylineEnable == false){
            Element Polygon = Placemark.addElement("Polygon");
            Element outerBoundaryIs = Polygon.addElement("outerBoundaryIs");
            Element LinearRing = outerBoundaryIs.addElement("LinearRing");
            LinearRing.addElement(new QName("coordinates")).addText("113.000000,23.000000,0.0 113.000000,23.000000,0.0 113.000000,23.000000,0.0");
        }else{
            Element Polygon = Placemark.addElement("Polygon");
            Element outerBoundaryIs = Polygon.addElement("outerBoundaryIs");
            Element LinearRing = outerBoundaryIs.addElement("LinearRing");
            LinearRing.addElement(new QName("coordinates")).addText("113.000000,23.000000,300.0 113.000000,23.000000,200.0 113.000000,23.000000,50.0");
        }

        // 云台俯仰角模式manual：手动控制云台俯仰角,fixed：固定为用户设置的俯仰角        
        Placemark.addElement(new QName(gimbalPitchMode, wpmlNamespace)).addText(gimbalPitchMode);
        // 云台俯仰角度
        if(gimbalPitchMode == "fixed"){
            Placemark.addElement(new QName("gimbalPitchAngle", wpmlNamespace)).addText(gimbalPitchAngle.toString());
        }

        return Placemark;
    }

    // 倾斜摄影模板元素
    public static Element generateMapping3d(Element Placemark,Integer inclinedGimbalPitch,Double inclinedFlightSpeed,String shootType,Integer direction,Integer margin,Double ellipsoidHeight,Double height,Namespace wpmlNamespace){
        //倾斜摄影模板会被生成五条航线，其中1条采集正射影像，4条采集倾斜影像。此元素用于设置倾斜影像采集时云台俯仰角度/速度。
        // 云台俯仰角,单位：度,对应机型云台可转动范围
        Placemark.addElement(new QName("inclinedGimbalPitch", wpmlNamespace)).addText(inclinedGimbalPitch.toString());

        // 飞行速度,单位：m/s,[1,15]
        Placemark.addElement(new QName("inclinedFlightSpeed", wpmlNamespace)).addText(inclinedFlightSpeed.toString());

        // 拍照模式（定时或定距）,	time：等时间拍照,distance：等间隔拍照
        // 建议使用“time”等时间拍照。在template.kml文件中定义“拍照模式”、“重叠率”和“飞行速度”，计算后得出间隔时间或间隔距离距离写入waylines.wpml中。
        Placemark.addElement(new QName("shootType", wpmlNamespace)).addText(shootType);

        // 航线方向，【0, 360】，单位：度
        Placemark.addElement(new QName("direction", wpmlNamespace)).addText(direction.toString());

        // 测区外扩距离,单位：m
        Placemark.addElement(new QName("margin", wpmlNamespace)).addText(margin.toString());

        // 全局航线高度（椭球高）
        // 如果 wpml:height 选用相对起飞点高度，则 wpml:ellipsoidHeight 和 wpml:height 相同；如果 wpml:height 选用 EGM96 海拔高度或 AGL 相对地面高度，则 wpml:ellipsoidHeight 由 wpml:height 做相应转换得到。
        Placemark.addElement(new QName("ellipsoidHeight", wpmlNamespace)).addText(ellipsoidHeight.toString());

        // 全局航线高度（EGM96海拔高度/相对起飞点高度/AGL相对地面高度）
        Placemark.addElement(new QName("height", wpmlNamespace)).addText(height.toString());


        Element Polygon = Placemark.addElement("Polygon");
        Element outerBoundaryIs = Polygon.addElement("outerBoundaryIs");
        Element LinearRing = outerBoundaryIs.addElement("LinearRing");
        LinearRing.addElement(new QName("coordinates")).addText("113.000000,23.000000,0.0 113.000000,23.000000,0.0 113.000000,23.000000,0.0");

        return Placemark;
    }

    // 航带飞行模板元素
    public static Element generateMappingStrip(Element Placemark,Boolean caliFlightEnable,String shootType,Integer direction,Integer margin,Boolean singleLineEnable,Double cuttingDistance,Boolean boundaryOptimEnable,Integer leftExtend,Integer rightExtend,Boolean includeCenterEnable,Double ellipsoidHeight,Double height,Boolean stripUseTemplateAltitude,Namespace wpmlNamespace){

        // 是否开启标定飞行
        Placemark.addElement(new QName("caliFlightEnable", wpmlNamespace)).addText(caliFlightEnable.toString());

        // 拍照模式（定时或定距）,	time：等时间拍照,distance：等间隔拍照
        // 建议使用“time”等时间拍照。在template.kml文件中定义“拍照模式”、“重叠率”和“飞行速度”，计算后得出间隔时间或间隔距离距离写入waylines.wpml中。
        Placemark.addElement(new QName("shootType", wpmlNamespace)).addText(shootType);

        // 航线方向，【0, 360】，单位：度
        Placemark.addElement(new QName("direction", wpmlNamespace)).addText(direction.toString());

        // 测区外扩距离,单位：m
        Placemark.addElement(new QName("margin", wpmlNamespace)).addText(margin.toString());

        // 是否开启单线飞行,0/false：不开启 1/true：开启
        Placemark.addElement(new QName("singleLineEnable", wpmlNamespace)).addText(singleLineEnable.toString());

        // 	每个子航带航线长度
        Placemark.addElement(new QName("cuttingDistance", wpmlNamespace)).addText(cuttingDistance.toString());

        // 是否开启边界优化,0/false：不开启 1/true：开启
        Placemark.addElement(new QName("boundaryOptimEnable", wpmlNamespace)).addText(boundaryOptimEnable.toString());

        //	航带左侧外扩距离,m
        Placemark.addElement(new QName("leftExtend", wpmlNamespace)).addText(leftExtend.toString());

        // 航带右侧外扩距离,m
        Placemark.addElement(new QName("rightExtend", wpmlNamespace)).addText(rightExtend.toString());

        // 是否包含中心线,0/false：不包含 1/true：包含
        Placemark.addElement(new QName("includeCenterEnable", wpmlNamespace)).addText(includeCenterEnable.toString());

        // 全局航线高度（椭球高）
        // 如果 wpml:height 选用相对起飞点高度，则 wpml:ellipsoidHeight 和 wpml:height 相同；如果 wpml:height 选用 EGM96 海拔高度或 AGL 相对地面高度，则 wpml:ellipsoidHeight 由 wpml:height 做相应转换得到。
        Placemark.addElement(new QName("ellipsoidHeight", wpmlNamespace)).addText(ellipsoidHeight.toString());

        // 全局航线高度（EGM96海拔高度/相对起飞点高度/AGL相对地面高度）
        Placemark.addElement(new QName("height", wpmlNamespace)).addText(height.toString());

        // 是否开启变高航带,该元素与“LineString”配合使用，开启后将按照椭球高读取其中的高度值。
        // !!其中高度值仅在 “wpml:stripUseTemplateAltitude” 开启时读取。
        Element LinearRing = Placemark.addElement("LinearRing");
        LinearRing.addElement(new QName("coordinates")).addText("113.000000,23.000000,0.0 113.000000,23.000000,0.0 113.000000,23.000000,0.0");

        return Placemark;
    }

    //  坐标系参数信息
    public static Element createCoordinateSystemParameters(Element waylineCoordinateSysParam,String heightMode,String positioningType,Double globalShootHeight,Boolean surfaceFollowModeEnable,Double surfaceRelativeHeight,Namespace wpmlNamespace){
       
        // 经纬度坐标系,当前固定使用WGS84坐标系
        waylineCoordinateSysParam.addElement(new QName("coordinateMode", wpmlNamespace)).addText("WGS84");

        // 航点高程参考平面
        // EGM96：使用海拔高编辑 relativeToStartPoint：使用相对点的高度进行编辑
        // realTimeFollowSurface: 使用实时仿地模式（仅用于建图航拍模版），仅支持M3E/M3T/M3M机型
        waylineCoordinateSysParam.addElement(new QName("heightMode", wpmlNamespace)).addText(heightMode);

        // 经纬度与高度数据源
        // GPS：位置数据采集来源为GPS/BDS/GLONASS/GALILEO等
        // RTKBaseStation：采集位置数据时，使用RTK基站进行差分定位
        // QianXun：采集位置数据时，使用千寻网络RTK进行差分定位
        // Custom：采集位置数据时，使用自定义网络RTK进行差分定位
        waylineCoordinateSysParam.addElement(new QName("positioningType", wpmlNamespace)).addText(positioningType);

        // 飞行器离被摄面高度（相对地面高）,除航点航线外均可使用
        // 用于计算拍照间距和GSD
        waylineCoordinateSysParam.addElement(new QName("globalShootHeight", wpmlNamespace)).addText(globalShootHeight.toString());

        // 是否开启仿地模式,0/false：不开启 1/true：开启，除航点航线外均可使用
        waylineCoordinateSysParam.addElement(new QName("surfaceFollowModeEnable", wpmlNamespace)).addText(surfaceFollowModeEnable.toString());

        // 仿地飞行离地高度（相对地面高），除航点航线外均可使用
        if(surfaceFollowModeEnable == true){
            waylineCoordinateSysParam.addElement(new QName("surfaceRelativeHeight", wpmlNamespace)).addText(surfaceRelativeHeight.toString());
        }

        return waylineCoordinateSysParam;
    }
    
    // 重叠率信息
    public static Element createOverlapRate(Element overlap,Integer orthoCameraOverlapH,Integer orthoCameraOverlapW,Integer inclinedCameraOverlapH,Integer inclinedCameraOverlapW,Namespace wpmlNamespace){
      // !! 单位均为百分比，取值范围[0,100] !!
        // 可见光航向重叠率（正射）
        overlap.addElement(new QName("orthoCameraOverlapH", wpmlNamespace)).addText(orthoCameraOverlapH.toString());

        // 	可见光旁向重叠率（正射）
        overlap.addElement(new QName("orthoCameraOverlapW", wpmlNamespace)).addText(orthoCameraOverlapW.toString());

        // 可见光航向重叠率（倾斜）
        overlap.addElement(new QName("inclinedCameraOverlapH", wpmlNamespace)).addText(inclinedCameraOverlapH.toString());

        // 可见光旁向重叠率（倾斜）
        overlap.addElement(new QName("inclinedCameraOverlapW", wpmlNamespace)).addText(inclinedCameraOverlapW.toString());

        return overlap;
    }

    // 建图航拍飞行器朝向参数
    public static Element createMapping2dUAVParam(Element mappingHeadingParam,String mappingHeadingMode,Integer mappingHeadingAngle,Namespace wpmlNamespace){
        // 飞行器偏航角模式
        // fixed:固定为用户设置的偏航角,followWayline:偏航角跟随航线
        mappingHeadingParam.addElement(new QName("mappingHeadingMode", wpmlNamespace)).addText(mappingHeadingMode);

        // 飞行器偏航角,[0,360],单位：度
        if(mappingHeadingMode == "fixed"){
            mappingHeadingParam.addElement(new QName("mappingHeadingAngle", wpmlNamespace)).addText(mappingHeadingAngle.toString());
        }
        return mappingHeadingParam;
    }
}
