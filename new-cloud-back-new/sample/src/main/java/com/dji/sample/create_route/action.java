package com.dji.sample.create_route;

import org.dom4j.Element;
import org.dom4j.Namespace;
import org.dom4j.QName;

public class action {
        private static final Namespace wpmlNamespace = new Namespace("wpml", "http://www.dji.com/wpmz/1.0.2");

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
        public static Element generateGimbalRotateActionActuatorFuncParam(Element actionGroup,Integer payloadPositionIndex,Integer gimbalPitchRotateEnable,Double gimbalPitchRotateAngle,Integer gimbalRollRotateEnable,Double gimbalRollRotateAngle,Integer gimbalYawRotateEnable,Double gimbalYawRotateAngle,Integer gimbalRotateTimeEnable){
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
