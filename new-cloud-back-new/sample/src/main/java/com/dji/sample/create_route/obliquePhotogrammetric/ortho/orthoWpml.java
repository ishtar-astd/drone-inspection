package com.dji.sample.create_route.obliquePhotogrammetric.ortho;

import org.dom4j.Element;
import org.dom4j.Namespace;
import org.dom4j.QName;

public class orthoWpml {
    // !!命名空间!!
    private static final Namespace wpmlNamespace = new Namespace("wpml", "http://www.dji.com/wpmz/1.0.2");
    // missionConfig
    public static Element generateMissConfig(Element Document,String flyToWaylineMode,String finishAction,String exitOnRCLost,String executeRCLostAction,Double takeOffSecurityHeight,Double globalTransitionalSpeed,Integer droneEnumValue,Integer droneSubEnumValue,Integer payloadEnumValue,Integer payloadPositionIndex) {
        Element missionConfig = Document.addElement(new QName("missionConfig",wpmlNamespace));
        missionConfig.addElement(new QName("flyToWaylineMode",wpmlNamespace)).addText(flyToWaylineMode);
        missionConfig.addElement(new QName("finishAction",wpmlNamespace)).addText(finishAction);
        missionConfig.addElement(new QName("exitOnRCLost",wpmlNamespace)).addText(exitOnRCLost);
        missionConfig.addElement(new QName("executeRCLostAction",wpmlNamespace)).addText(executeRCLostAction);
        missionConfig.addElement(new QName("takeOffSecurityHeight",wpmlNamespace)).addText(takeOffSecurityHeight.toString());
        missionConfig.addElement(new QName("globalTransitionalSpeed",wpmlNamespace)).addText(globalTransitionalSpeed.toString());
        generateDroneInfo(missionConfig,droneEnumValue,droneSubEnumValue);
        generatePayloadInfo(missionConfig,payloadEnumValue,payloadPositionIndex);

        return missionConfig;
    }
    // missionConfig-droneInfo
    public static Element generateDroneInfo(Element missionConfig,Integer droneEnumValue,Integer droneSubEnumValue) {
        Element droneInfo = missionConfig.addElement(new QName("droneInfo",wpmlNamespace));
        droneInfo.addElement(new QName("droneEnumValue",wpmlNamespace)).addText(droneEnumValue.toString());
        droneInfo.addElement(new QName("droneSubEnumValue", wpmlNamespace)).addText(droneSubEnumValue.toString());
        return droneInfo;
    }
    // missionConfig-payloadInfo
    public static Element generatePayloadInfo(Element missionConfig,Integer payloadEnumValue,Integer payloadPositionIndex) {
        Element payloadInfo = missionConfig.addElement(new QName("payloadInfo",wpmlNamespace));
        payloadInfo.addElement(new QName("payloadEnumValue",wpmlNamespace)).addText(payloadEnumValue.toString());
        payloadInfo.addElement(new QName("payloadPositionIndex", wpmlNamespace)).addText(payloadPositionIndex.toString());
        return payloadInfo;
    }
    // !!folder-航点模板!!
    public static Element generateFolderTemplate(Element Folder,Integer templateId,Integer waylineId,String executeHeightMode,Double autoFlightSpeed){
        Folder.addElement(new QName("templateId",wpmlNamespace)).addText(templateId.toString());
        Folder.addElement(new QName("waylineId",wpmlNamespace)).addText(waylineId.toString());
        Folder.addElement(new QName("executeHeightMode",wpmlNamespace)).addText(executeHeightMode);
        Folder.addElement(new QName("autoFlightSpeed",wpmlNamespace)).addText(autoFlightSpeed.toString());
        return Folder;
    }
    // !!folder-Placemark!!
    public static Element generatePlacemark(Element Folder,Integer useStraightLine,Double[] coordinates,Integer index,Double executeHeight,Double waypointSpeed,String waypointHeadingMode,Double waypointHeadingAngle,Double[] waypointPoiPoint,Integer waypointHeadingAngleEnable,String waypointHeadingPathMode,Integer waypointHeadingPoiIndex,String waypointTurnMode,Double waypointTurnDampingDist){
        Element Placemark = Folder.addElement("Placemark");
        Element Point = Placemark.addElement("Point");
       
        if(useStraightLine != 0 && useStraightLine != 1){
            throw new IllegalArgumentException("useStraightLine must be 0 or 1");
        }
        Point.addElement("coordinates").addText(coordinates[0].toString()+","+coordinates[1].toString());
        Placemark.addElement(new QName("index",wpmlNamespace)).addText(index.toString());
        Placemark.addElement(new QName("executeHeight",wpmlNamespace)).addText(executeHeight.toString());
        Placemark.addElement(new QName("waypointSpeed",wpmlNamespace)).addText(waypointSpeed.toString());
        Placemark.addElement(new QName("useStraightLine",wpmlNamespace)).addText(useStraightLine.toString());
        generatePlacemarkWaypointHeadingParam(Placemark,waypointHeadingMode,waypointHeadingAngle,waypointPoiPoint,waypointHeadingAngleEnable,waypointHeadingPathMode,waypointHeadingPoiIndex);
        generatePlacemarkWaypointTurnParam(Placemark,waypointTurnMode,waypointTurnDampingDist);

        return Placemark;
    }
    // Placemark-waypointHeadingParam
    public static Element generatePlacemarkWaypointHeadingParam(Element Placemark,String waypointHeadingMode,Double waypointHeadingAngle,Double[] waypointPoiPoint,Integer waypointHeadingAngleEnable,String waypointHeadingPathMode,Integer waypointHeadingPoiIndex){
        if(waypointHeadingAngleEnable != 0 && waypointHeadingAngleEnable != 1){
            throw new IllegalArgumentException("waypointHeadingAngleEnable must be 0 or 1");
        }
        
        Element waypointHeadingParam = Placemark.addElement(new QName("waypointHeadingParam",wpmlNamespace));
        
        waypointHeadingParam.addElement(new QName("waypointHeadingMode",wpmlNamespace)).addText(waypointHeadingMode);
        waypointHeadingParam.addElement(new QName("waypointHeadingAngle",wpmlNamespace)).addText(waypointHeadingAngle.toString());
        waypointHeadingParam.addElement(new QName("waypointPoiPoint",wpmlNamespace)).addText(waypointPoiPoint[0].toString()+","+waypointPoiPoint[1].toString());
        waypointHeadingParam.addElement(new QName("waypointHeadingAngleEnable",wpmlNamespace)).addText(waypointHeadingAngleEnable.toString());
        waypointHeadingParam.addElement(new QName("waypointHeadingPathMode",wpmlNamespace)).addText(waypointHeadingPathMode);
        waypointHeadingParam.addElement(new QName("waypointHeadingPoiIndex",wpmlNamespace)).addText(waypointHeadingPoiIndex.toString());

        return waypointHeadingParam;
    }
    // Placemark-waypointTurnParam
    public static Element generatePlacemarkWaypointTurnParam(Element Placemark,String waypointTurnMode,Double waypointTurnDampingDist){
        Element waypointTurnParam = Placemark.addElement(new QName("waypointTurnParam",wpmlNamespace));
        waypointTurnParam.addElement(new QName("waypointTurnMode",wpmlNamespace)).addText(waypointTurnMode);
        waypointTurnParam.addElement(new QName("waypointTurnDampingDist",wpmlNamespace)).addText(waypointTurnDampingDist.toString());

        return waypointTurnParam;
    }
        // !!folder-ActionGroup!!
        public static Element generateActionGroup(Element Placemark,Integer actionGroupId,Integer actionGroupStartIndex,Integer actionGroupEndIndex) {
            Element actionGroup = Placemark.addElement(new QName("actionGroup",wpmlNamespace));
            actionGroup.addElement(new QName("actionGroupId",wpmlNamespace)).addText(actionGroupId.toString());
            actionGroup.addElement(new QName("actionGroupStartIndex",wpmlNamespace)).addText(actionGroupStartIndex.toString());
            actionGroup.addElement(new QName("actionGroupEndIndex",wpmlNamespace)).addText(actionGroupEndIndex.toString());
            actionGroup.addElement(new QName("actionGroupMode",wpmlNamespace)).addText("sequence");
            return actionGroup;
        }
     
        //  actionGroup-actionTrigger
        public static Element generateActionTrigger(Element actionGroup,String actionTriggerType) {
            Element actionTrigger = actionGroup.addElement(new QName("actionTrigger",wpmlNamespace));
            actionTrigger.addElement(new QName("actionTriggerType",wpmlNamespace)).addText(actionTriggerType);
    
            return actionTrigger;
        }
    
        // action - type 
        public static Element generateActionSamePart(Element actionGroup,Integer actionId,String actionActuatorFunc) {
            Element action = actionGroup.addElement(new QName("action",wpmlNamespace));
            action.addElement(new QName("actionId",wpmlNamespace)).addText(actionId.toString());
            action.addElement(new QName("actionActuatorFunc",wpmlNamespace)).addText(actionActuatorFunc);
    
            return action;
        }
    
        // action(gimbal rotate、take photo...)-actionActuatorFuncParam
        // takePhoto
        public static Element generatePhotoActionActuatorFuncParam(Element actionGroup,Integer actionId,Integer payloadPositionIndex,String fileSuffix){
            Element action = actionGroup.addElement(new QName("action",wpmlNamespace));
            action.addElement(new QName("actionId",wpmlNamespace)).addText(actionId.toString());
            action.addElement(new QName("actionActuatorFunc",wpmlNamespace)).addText("takePhoto");
            Element actionActuatorFuncParam = action.addElement(new QName("actionActuatorFuncParam",wpmlNamespace));
            actionActuatorFuncParam.addElement(new QName("payloadPositionIndex",wpmlNamespace)).addText(payloadPositionIndex.toString());
            actionActuatorFuncParam.addElement(new QName("fileSuffix",wpmlNamespace)).addText(fileSuffix);
    
            return actionActuatorFuncParam;
        }

        // gimbalRotate
        public static Element generateGimbalRotateActionActuatorFuncParam(Element actionGroup,Integer payloadPositionIndex,Integer gimbalPitchRotateEnable,Double gimbalPitchRotateAngle,Integer gimbalRollRotateEnable,Double gimbalRollRotateAngle,Integer gimbalYawRotateEnable,Double gimbalYawRotateAngle,Integer gimbalRotateTimeEnable,Double gimbalRotateTime){
            Element action = actionGroup.addElement(new QName("action",wpmlNamespace));
            action.addElement(new QName("actionId",wpmlNamespace)).addText("1");
            action.addElement(new QName("actionActuatorFunc",wpmlNamespace)).addText("gimbalRotate");
            
            if(gimbalPitchRotateEnable != 0 && gimbalPitchRotateEnable != 1){
               throw new IllegalArgumentException("gimbalPitchRotateEnable must be 0 or 1");
            }
            if(gimbalRollRotateEnable != 0 && gimbalRollRotateEnable != 1){
               throw new IllegalArgumentException("gimbalRollRotateEnable must be 0 or 1");
            }
            if(gimbalYawRotateEnable != 0 && gimbalYawRotateEnable != 1){
               throw new IllegalArgumentException("gimbalYawRotateEnable must be 0 or 1");
            }
            if(gimbalRotateTimeEnable != 0 && gimbalRotateTimeEnable != 1){
               throw new IllegalArgumentException("gimbalRotateTimeEnable must be 0 or 1");
            }

            Element actionActuatorFuncParam = action.addElement(new QName("actionActuatorFuncParam",wpmlNamespace));
            actionActuatorFuncParam.addElement(new QName("gimbalHeadingYawBase",wpmlNamespace)).addText("north");
            actionActuatorFuncParam.addElement(new QName("gimbalRotateMode",wpmlNamespace)).addText("absoluteAngle");
            actionActuatorFuncParam.addElement(new QName("payloadPositionIndex",wpmlNamespace)).addText(payloadPositionIndex.toString());
            actionActuatorFuncParam.addElement(new QName("gimbalPitchRotateEnable",wpmlNamespace)).addText(gimbalPitchRotateEnable.toString());
            actionActuatorFuncParam.addElement(new QName("gimbalPitchRotateAngle",wpmlNamespace)).addText(gimbalPitchRotateAngle.toString());
            actionActuatorFuncParam.addElement(new QName("gimbalRollRotateEnable",wpmlNamespace)).addText(gimbalRollRotateEnable.toString());
            actionActuatorFuncParam.addElement(new QName("gimbalRollRotateAngle",wpmlNamespace)).addText(gimbalRollRotateAngle.toString());
            actionActuatorFuncParam.addElement(new QName("gimbalYawRotateEnable",wpmlNamespace)).addText(gimbalYawRotateEnable.toString());
            actionActuatorFuncParam.addElement(new QName("gimbalYawRotateAngle",wpmlNamespace)).addText(gimbalYawRotateAngle.toString());
            actionActuatorFuncParam.addElement(new QName("gimbalRotateTimeEnable",wpmlNamespace)).addText(gimbalRotateTimeEnable.toString());
    
            return actionActuatorFuncParam;
        }

        // startRecord
        public static Element generateStartRecordActionActuatorFuncParam(Element actionGroup, Integer actionId, Integer payloadPositionIndex, String fileSuffix, String payloadLensIndex, Boolean useGlobalPayloadLensIndex) {
            Element action = actionGroup.addElement(new QName("action", wpmlNamespace));
            action.addElement(new QName("actionId", wpmlNamespace)).addText(actionId.toString());
            action.addElement(new QName("actionActuatorFunc", wpmlNamespace)).addText("startRecord");
            Element actionActuatorFuncParam = action.addElement(new QName("actionActuatorFuncParam", wpmlNamespace));
            actionActuatorFuncParam.addElement(new QName("payloadPositionIndex", wpmlNamespace)).addText(payloadPositionIndex.toString());
            actionActuatorFuncParam.addElement(new QName("fileSuffix", wpmlNamespace)).addText(fileSuffix);
            actionActuatorFuncParam.addElement(new QName("payloadLensIndex", wpmlNamespace)).addText(payloadLensIndex);
            actionActuatorFuncParam.addElement(new QName("useGlobalPayloadLensIndex", wpmlNamespace)).addText(useGlobalPayloadLensIndex.toString());
            return actionActuatorFuncParam;
        }

        // stopRecord
        public static Element generateStopRecordActionActuatorFuncParam(Element actionGroup, Integer actionId, Integer payloadPositionIndex) {
            Element action = actionGroup.addElement(new QName("action", wpmlNamespace));
            action.addElement(new QName("actionId", wpmlNamespace)).addText(actionId.toString());
            action.addElement(new QName("actionActuatorFunc", wpmlNamespace)).addText("stopRecord");
            Element actionActuatorFuncParam = action.addElement(new QName("actionActuatorFuncParam", wpmlNamespace));
            actionActuatorFuncParam.addElement(new QName("payloadPositionIndex", wpmlNamespace)).addText(payloadPositionIndex.toString());
            return actionActuatorFuncParam;
        }

        // focus
        public static Element generateFocusActionActuatorFuncParam(Element actionGroup, Integer actionId, Integer payloadPositionIndex, Boolean isPointFocus, Double focusX, Double focusY, Double focusRegionWidth, Double focusRegionHeight, Boolean isInfiniteFocus) {
            Element action = actionGroup.addElement(new QName("action", wpmlNamespace));
            action.addElement(new QName("actionId", wpmlNamespace)).addText(actionId.toString());
            action.addElement(new QName("actionActuatorFunc", wpmlNamespace)).addText("focus");
            Element actionActuatorFuncParam = action.addElement(new QName("actionActuatorFuncParam", wpmlNamespace));
            actionActuatorFuncParam.addElement(new QName("payloadPositionIndex", wpmlNamespace)).addText(payloadPositionIndex.toString());
            actionActuatorFuncParam.addElement(new QName("isPointFocus", wpmlNamespace)).addText(isPointFocus.toString());
            actionActuatorFuncParam.addElement(new QName("focusX", wpmlNamespace)).addText(focusX.toString());
            actionActuatorFuncParam.addElement(new QName("focusY", wpmlNamespace)).addText(focusY.toString());
            if (!isPointFocus) {
                actionActuatorFuncParam.addElement(new QName("focusRegionWidth", wpmlNamespace)).addText(focusRegionWidth.toString());
                actionActuatorFuncParam.addElement(new QName("focusRegionHeight", wpmlNamespace)).addText(focusRegionHeight.toString());
            }
            actionActuatorFuncParam.addElement(new QName("isInfiniteFocus", wpmlNamespace)).addText(isInfiniteFocus.toString());
            return actionActuatorFuncParam;
        }

        // zoom
        public static Element generateZoomActionActuatorFuncParam(Element actionGroup, Integer actionId, Integer payloadPositionIndex, Double focalLength) {
            Element action = actionGroup.addElement(new QName("action", wpmlNamespace));
            action.addElement(new QName("actionId", wpmlNamespace)).addText(actionId.toString());
            action.addElement(new QName("actionActuatorFunc", wpmlNamespace)).addText("zoom");
            Element actionActuatorFuncParam = action.addElement(new QName("actionActuatorFuncParam", wpmlNamespace));
            actionActuatorFuncParam.addElement(new QName("payloadPositionIndex", wpmlNamespace)).addText(payloadPositionIndex.toString());
            actionActuatorFuncParam.addElement(new QName("focalLength", wpmlNamespace)).addText(focalLength.toString());
            return actionActuatorFuncParam;
        }

        // hover 
        public static Element generateHoverActionActuatorFuncParam(Element actionGroup, Integer actionId, Double hoverTime) {
            Element action = actionGroup.addElement(new QName("action", wpmlNamespace));
            action.addElement(new QName("actionId", wpmlNamespace)).addText(actionId.toString());
            action.addElement(new QName("actionActuatorFunc", wpmlNamespace)).addText("hover");
            Element actionActuatorFuncParam = action.addElement(new QName("actionActuatorFuncParam", wpmlNamespace));
            actionActuatorFuncParam.addElement(new QName("hoverTime", wpmlNamespace)).addText(hoverTime.toString());
            return actionActuatorFuncParam;
        }

        // rotateYaw
        public static Element generateRotateYawActionActuatorFuncParam(Element actionGroup, Integer actionId, Double aircraftHeading, String aircraftPathMode) {
            Element action = actionGroup.addElement(new QName("action", wpmlNamespace));
            action.addElement(new QName("actionId", wpmlNamespace)).addText(actionId.toString());
            action.addElement(new QName("actionActuatorFunc", wpmlNamespace)).addText("rotateYaw");
            Element actionActuatorFuncParam = action.addElement(new QName("actionActuatorFuncParam", wpmlNamespace));
            actionActuatorFuncParam.addElement(new QName("aircraftHeading", wpmlNamespace)).addText(aircraftHeading.toString());
            actionActuatorFuncParam.addElement(new QName("aircraftPathMode", wpmlNamespace)).addText(aircraftPathMode);
            return actionActuatorFuncParam;
        }

        // panoShot
        public static Element generatePanoShotActionActuatorFuncParam(Element actionGroup, Integer actionId, Integer payloadPositionIndex, String payloadLensIndex, Boolean useGlobalPayloadLensIndex, String panoShotSubMode) {
            Element action = actionGroup.addElement(new QName("action", wpmlNamespace));
            action.addElement(new QName("actionId", wpmlNamespace)).addText(actionId.toString());
            action.addElement(new QName("actionActuatorFunc", wpmlNamespace)).addText("panoShot");
            Element actionActuatorFuncParam = action.addElement(new QName("actionActuatorFuncParam", wpmlNamespace));
            actionActuatorFuncParam.addElement(new QName("payloadPositionIndex", wpmlNamespace)).addText(payloadPositionIndex.toString());
            actionActuatorFuncParam.addElement(new QName("payloadLensIndex", wpmlNamespace)).addText(payloadLensIndex);
            actionActuatorFuncParam.addElement(new QName("useGlobalPayloadLensIndex", wpmlNamespace)).addText(useGlobalPayloadLensIndex.toString());
            actionActuatorFuncParam.addElement(new QName("panoShotSubMode", wpmlNamespace)).addText(panoShotSubMode);
            return actionActuatorFuncParam;
        }

        // recordPointCloud
        public static Element generateRecordPointCloudActionActuatorFuncParam(Element actionGroup, Integer actionId, Integer payloadPositionIndex, String recordPointCloudOperate) {
            Element action = actionGroup.addElement(new QName("action", wpmlNamespace));
            action.addElement(new QName("actionId", wpmlNamespace)).addText(actionId.toString());
            action.addElement(new QName("actionActuatorFunc", wpmlNamespace)).addText("recordPointCloud");
            Element actionActuatorFuncParam = action.addElement(new QName("actionActuatorFuncParam", wpmlNamespace));
            actionActuatorFuncParam.addElement(new QName("payloadPositionIndex", wpmlNamespace)).addText(payloadPositionIndex.toString());
            actionActuatorFuncParam.addElement(new QName("recordPointCloudOperate", wpmlNamespace)).addText(recordPointCloudOperate);
            return actionActuatorFuncParam;
        }
}
