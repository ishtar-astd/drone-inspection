package com.dji.sample.create_route.pointLine.template02;

import java.io.File;
import java.io.FileOutputStream;
import java.io.IOException;
import java.util.Arrays;

import org.dom4j.Document;
import org.dom4j.DocumentHelper;
import org.dom4j.Element;
import org.dom4j.Namespace;
import org.dom4j.QName;
import org.dom4j.io.OutputFormat;
import org.dom4j.io.XMLWriter;
import org.springframework.web.bind.annotation.RestController;

@RestController
public class DJIKml {
    // !!命名空间!!
    private static final Namespace wpmlNamespace = new Namespace("wpml", "http://www.dji.com/wpmz/1.0.2");
    // missionConfig
    public static Element generateMissConfig(Element Document,String flyToWaylineMode,String finishAction,String exitOnRCLost,String executeRCLostAction,Double takeOffSecurityHeight,Double[] takeOffRefPoint,Double takeOffRefPointAGLHeight,Double globalTransitionalSpeed,Double globalRTHHeight,Integer droneEnumValue,Integer droneSubEnumValue,Integer payloadEnumValue,Integer payloadPositionIndex) {
        Element missionConfig = Document.addElement(new QName("missionConfig",wpmlNamespace));
        missionConfig.addElement(new QName("flyToWaylineMode",wpmlNamespace)).addText(flyToWaylineMode);
        missionConfig.addElement(new QName("finishAction",wpmlNamespace)).addText(finishAction);
        missionConfig.addElement(new QName("exitOnRCLost",wpmlNamespace)).addText(exitOnRCLost);
        missionConfig.addElement(new QName("executeRCLostAction",wpmlNamespace)).addText(executeRCLostAction);
        missionConfig.addElement(new QName("takeOffSecurityHeight",wpmlNamespace)).addText(takeOffSecurityHeight.toString());
        // missionConfig.addElement(new QName("takeOffRefPoint",wpmlNamespace)).addText(takeOffRefPoint[0].toString()+","+takeOffRefPoint[1].toString()+","+takeOffRefPoint[2].toString());
        // missionConfig.addElement(new QName("takeOffRefPointAGLHeight",wpmlNamespace)).addText(takeOffRefPointAGLHeight.toString());
        missionConfig.addElement(new QName("globalTransitionalSpeed",wpmlNamespace)).addText(globalTransitionalSpeed.toString());
        missionConfig.addElement(new QName("globalRTHHeight",wpmlNamespace)).addText(globalRTHHeight.toString());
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

    // !!folder-公共模板!!
    public static Element generateFolderTemplate(Element Folder,String templateType,Integer templateId,Double autoFlightSpeed) {
        Folder.addElement(new QName("templateType",wpmlNamespace)).addText(templateType);
        Folder.addElement(new QName("templateId",wpmlNamespace)).addText(templateId.toString());
        Folder.addElement(new QName("autoFlightSpeed",wpmlNamespace)).addText(autoFlightSpeed.toString());
    
        return Folder;
    }
    // !!folder-航点模板!!
    public static Element generateWaypointTemplate(Element Folder,Double globalHeight,String gimbalPitchMode,String globalWaypointTurnMode,Integer globalUseStraightLine){
        if(!globalUseStraightLine.equals(0) && !globalUseStraightLine.equals(1)){
            throw new IllegalArgumentException("globalUseStraightLine must be 0 or 1");
        }
        Folder.addElement(new QName("globalHeight",wpmlNamespace)).addText(globalHeight.toString());
        Folder.addElement(new QName("gimbalPitchMode",wpmlNamespace)).addText(gimbalPitchMode);
        Folder.addElement(new QName("globalWaypointTurnMode",wpmlNamespace)).addText(globalWaypointTurnMode);
        Folder.addElement(new QName("globalUseStraightLine",wpmlNamespace)).addText(globalUseStraightLine.toString());

        return Folder;
    }
    // template-waylineCoordinateSysParam
    // public static Element generateWaylineCoordinateSysParam(Element Folder,String coordinateMode,String heightMode ,String positioningType,Integer surfaceFollowModeEnable) {
    //     if(!surfaceFollowModeEnable.equals(0) && !surfaceFollowModeEnable.equals(1)){
    //         throw new IllegalArgumentException("surfaceFollowModeEnable must be 0 or 1");
    //     }
    //     Element waylineCoordinateSysParams = Folder.addElement(new QName("waylineCoordinateSysParam",wpmlNamespace));
    //     waylineCoordinateSysParams.addElement(new QName("coordinateMode",wpmlNamespace)).addText(coordinateMode);
    //     waylineCoordinateSysParams.addElement(new QName("heightMode",wpmlNamespace)).addText(heightMode);
    //     waylineCoordinateSysParams.addElement(new QName("positioningType",wpmlNamespace)).addText(positioningType);
    //     waylineCoordinateSysParams.addElement(new QName("surfaceFollowModeEnable",wpmlNamespace)).addText(surfaceFollowModeEnable.toString());
    //     return waylineCoordinateSysParams;
    // }
    public static Element generateWaylineCoordinateSysParam(Element Folder,String coordinateMode,String heightMode,Double globalShootHeight,String positioningType,Integer surfaceFollowModeEnable,Double surfaceRelativeHeight ) {
        if(!surfaceFollowModeEnable.equals(0) && !surfaceFollowModeEnable.equals(1)){
            throw new IllegalArgumentException("surfaceFollowModeEnable must be 0 or 1");
        }
        Element waylineCoordinateSysParams = Folder.addElement(new QName("waylineCoordinateSysParam",wpmlNamespace));
        waylineCoordinateSysParams.addElement(new QName("coordinateMode",wpmlNamespace)).addText(coordinateMode);
        waylineCoordinateSysParams.addElement(new QName("heightMode",wpmlNamespace)).addText(heightMode);
        waylineCoordinateSysParams.addElement(new QName("positioningType",wpmlNamespace)).addText(positioningType);
        // 仅适用于模板类型mapping2d，mapping3d，mappingStrip
        // waylineCoordinateSysParams.addElement(new QName("globalShootHeight",wpmlNamespace)).addText(globalShootHeight.toString());
        // waylineCoordinateSysParams.addElement(new QName("surfaceFollowModeEnable",wpmlNamespace)).addText(surfaceFollowModeEnable.toString());
        // waylineCoordinateSysParams.addElement(new QName("surfaceRelativeHeight",wpmlNamespace)).addText(surfaceRelativeHeight.toString());
        return waylineCoordinateSysParams;
    }
    // template-globalWaypointHeadingParam
    public static Element generateGlobalWaypointHeadingParam(Element Folder,String waypointHeadingMode,String waypointHeadingPathMode)
    {
        Element globalWaypointHeadingParam = Folder.addElement(new QName("globalWaypointHeadingParam",wpmlNamespace));
        globalWaypointHeadingParam.addElement(new QName("waypointHeadingMode",wpmlNamespace)).addText(waypointHeadingMode);
        globalWaypointHeadingParam.addElement(new QName("waypointHeadingPathMode",wpmlNamespace)).addText(waypointHeadingPathMode);
        return globalWaypointHeadingParam;
    }
    
    // !!folder-Placemark!!
    public static Element generatePlacemark(Element Folder,Double[] coordinates,Integer index,Double ellipsoidHeight,Double height,Integer useGlobalHeight,Integer useGlobalSpeed,Integer useGlobalHeadingParam,Integer useGlobalTurnParam,Double gimbalPitchAngle) {
        if(!useGlobalHeight.equals(0) && !useGlobalHeight.equals(1)){
            throw new IllegalArgumentException("useGlobalHeight must be 0 or 1");
        }
        if(!useGlobalSpeed.equals(0) && !useGlobalSpeed.equals(1)){
            throw new IllegalArgumentException("useGlobalSpeed must be 0 or 1");
        }
        if(!useGlobalHeadingParam.equals(0) && !useGlobalHeadingParam.equals(1)){
            throw new IllegalArgumentException("useGlobalHeadingParam must be 0 or 1");
        }
        if(!useGlobalTurnParam.equals(0) && !useGlobalTurnParam.equals(1)){
            throw new IllegalArgumentException("useGlobalTurnParam must be 0 or 1");
        }
        
        Element Placemark = Folder.addElement("Placemark");
        Element Point = Placemark.addElement("Point");
        Point.addElement("coordinates").addText(coordinates[0].toString()+","+coordinates[1].toString());
        Placemark.addElement(new QName("index",wpmlNamespace)).addText(index.toString());
        Placemark.addElement(new QName("ellipsoidHeight",wpmlNamespace)).addText(ellipsoidHeight.toString());
        Placemark.addElement(new QName("height",wpmlNamespace)).addText(height.toString());
        Placemark.addElement(new QName("useGlobalHeight",wpmlNamespace)).addText(useGlobalHeight.toString());
        Placemark.addElement(new QName("useGlobalSpeed",wpmlNamespace)).addText(useGlobalSpeed.toString());
        Placemark.addElement(new QName("useGlobalHeadingParam",wpmlNamespace)).addText(useGlobalHeadingParam.toString());
        Placemark.addElement(new QName("useGlobalTurnParam",wpmlNamespace)).addText(useGlobalTurnParam.toString());
        Placemark.addElement(new QName("gimbalPitchAngle",wpmlNamespace)).addText(gimbalPitchAngle.toString());
        
        return Placemark;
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
    public static Element generatePhotoActionActuatorFuncParam(Element action,Integer payloadPositionIndex,String fileSuffix){
        Element actionActuatorFuncParam = action.addElement(new QName("actionActuatorFuncParam",wpmlNamespace));
        actionActuatorFuncParam.addElement(new QName("payloadPositionIndex",wpmlNamespace)).addText(payloadPositionIndex.toString());
        actionActuatorFuncParam.addElement(new QName("fileSuffix",wpmlNamespace)).addText(fileSuffix);

        return actionActuatorFuncParam;
    }
    public static Element generateGimbalRotateActionActuatorFuncParam(Element action,Integer payloadPositionIndex,Integer gimbalPitchRotateEnable,Double gimbalPitchRotateAngle,Integer gimbalRollRotateEnable,Double gimbalRollRotateAngle,Integer gimbalYawRotateEnable,Double gimbalYawRotateAngle,Integer gimbalRotateTimeEnable){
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

}   