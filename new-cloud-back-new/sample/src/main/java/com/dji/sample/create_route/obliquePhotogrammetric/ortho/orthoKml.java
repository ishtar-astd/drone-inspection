package com.dji.sample.create_route.obliquePhotogrammetric.ortho;


import java.io.File;
import java.io.FileOutputStream;
import java.io.IOException;
import java.util.Arrays;
import java.util.List;

import org.dom4j.Document;
import org.dom4j.DocumentHelper;
import org.dom4j.Element;
import org.dom4j.Namespace;
import org.dom4j.QName;
import org.dom4j.io.OutputFormat;
import org.dom4j.io.XMLWriter;
import org.springframework.web.bind.annotation.RestController;

import com.dji.sample.create_route.obliquePhotogrammetric.ortho.model.orthoParam;

@RestController
public class orthoKml {
    // !!命名空间!!
    private static final Namespace wpmlNamespace = new Namespace("wpml", "http://www.dji.com/wpmz/1.0.2");
    // missionConfig
    public static Element generateMissConfig(Element Document,String flyToWaylineMode,String finishAction,String exitOnRCLost,String executeRCLostAction,Double globalRTHHeight,Double takeOffSecurityHeight,Double[] takeOffRefPoint,Double takeOffRefPointAGLHeight,Double globalTransitionalSpeed,Integer droneEnumValue,Integer droneSubEnumValue,Integer payloadEnumValue,Integer payloadPositionIndex) {
        Element missionConfig = Document.addElement(new QName("missionConfig",wpmlNamespace));
        missionConfig.addElement(new QName("flyToWaylineMode",wpmlNamespace)).addText(flyToWaylineMode);
        missionConfig.addElement(new QName("finishAction",wpmlNamespace)).addText(finishAction);
        missionConfig.addElement(new QName("exitOnRCLost",wpmlNamespace)).addText(exitOnRCLost);
        missionConfig.addElement(new QName("executeRCLostAction",wpmlNamespace)).addText(executeRCLostAction);
        // RTHeight全局返航高度
        missionConfig.addElement(new QName("globalRTHHeight",wpmlNamespace)).addText(globalRTHHeight.toString());
        missionConfig.addElement(new QName("takeOffSecurityHeight",wpmlNamespace)).addText(takeOffSecurityHeight.toString());
        // missionConfig.addElement(new QName("takeOffRefPoint",wpmlNamespace)).addText(takeOffRefPoint[0].toString()+","+takeOffRefPoint[1].toString()+","+takeOffRefPoint[2].toString());
        // missionConfig.addElement(new QName("takeOffRefPointAGLHeight",wpmlNamespace)).addText(takeOffRefPointAGLHeight.toString());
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

    // !!folder-公共模板!!
    public static Element generateFolderTemplate(Element Folder,String templateType,Integer templateId,String executeHeightMode,Double autoFlightSpeed) {
        Folder.addElement(new QName("templateType",wpmlNamespace)).addText(templateType);
        Folder.addElement(new QName("templateId",wpmlNamespace)).addText(templateId.toString());
        Folder.addElement(new QName("executeHeightMode",wpmlNamespace)).addText(executeHeightMode);
        Folder.addElement(new QName("autoFlightSpeed",wpmlNamespace)).addText(autoFlightSpeed.toString());
    
        return Folder;
    }
    // !!folder-航点模板!!
    public static Element generateWaypointTemplate(Element Placemark,Integer caliFlightEnable,Integer elevationOptimizeEnable,Integer smartObliqueEnable,Integer isLookAtSceneSet,Integer efficiencyFlightModeEnable,Integer smartObliqueGimbalPitch,String shootType,Integer direction,Integer margin,Double ellipsoidHeight,Double height,Integer facadeWaylineEnable){
        if(caliFlightEnable != 0 && caliFlightEnable != 1){
            throw new IllegalArgumentException("caliFlightEnable must be 0 or 1");
        }
        if(elevationOptimizeEnable != 0 && elevationOptimizeEnable != 1){
            throw new IllegalArgumentException("elevationOptimizeEnable must be 0 or 1");
        }
        if(smartObliqueEnable != 0 && smartObliqueEnable != 1){
            throw new IllegalArgumentException("smartObliqueEnable must be 0 or 1");
        }
        if(facadeWaylineEnable != 0 && facadeWaylineEnable != 1){
            throw new IllegalArgumentException("facadeWaylineEnable must be 0 or 1");
        }
        if(isLookAtSceneSet != 0 && isLookAtSceneSet != 1){
            throw new IllegalArgumentException("isLookAtSceneSet must be 0 or 1");
        }
        if(efficiencyFlightModeEnable != 0 && efficiencyFlightModeEnable != 1){
            throw new IllegalArgumentException("efficiencyFlightModeEnable must be 0 or 1");
        }

        Placemark.addElement(new QName("caliFlightEnable",wpmlNamespace)).addText(caliFlightEnable.toString());
        Placemark.addElement(new QName("elevationOptimizeEnable",wpmlNamespace)).addText(elevationOptimizeEnable.toString());
        Placemark.addElement(new QName("smartObliqueEnable",wpmlNamespace)).addText(smartObliqueEnable.toString());
        Placemark.addElement(new QName("isLookAtSceneSet",wpmlNamespace)).addText(isLookAtSceneSet.toString());
        Placemark.addElement(new QName("efficiencyFlightModeEnable",wpmlNamespace)).addText(efficiencyFlightModeEnable.toString());
        Placemark.addElement(new QName("smartObliqueGimbalPitch",wpmlNamespace)).addText(smartObliqueGimbalPitch.toString());
        Placemark.addElement(new QName("shootType",wpmlNamespace)).addText(shootType);
        Placemark.addElement(new QName("direction",wpmlNamespace)).addText(direction.toString());
        Placemark.addElement(new QName("margin",wpmlNamespace)).addText(margin.toString());
        Placemark.addElement(new QName("ellipsoidHeight",wpmlNamespace)).addText(ellipsoidHeight.toString());
        Placemark.addElement(new QName("height",wpmlNamespace)).addText(height.toString());
        Placemark.addElement(new QName("facadeWaylineEnable",wpmlNamespace)).addText(facadeWaylineEnable.toString());

        return Placemark;
    }

    // 重叠度
    public static Element generateOverlap(Element Placemark,Integer orthoLidarOverlapH,Integer orthoLidarOverlapW,Integer orthoCameraOverlapH,Integer orthoCameraOverlapW) {
        Element overlap = Placemark.addElement(new QName("overlap",wpmlNamespace));
        overlap.addElement(new QName("orthoLidarOverlapH",wpmlNamespace)).addText(orthoLidarOverlapH.toString());
        overlap.addElement(new QName("orthoLidarOverlapW",wpmlNamespace)).addText(orthoLidarOverlapW.toString());
        overlap.addElement(new QName("orthoCameraOverlapH",wpmlNamespace)).addText(orthoCameraOverlapH.toString());
        overlap.addElement(new QName("orthoCameraOverlapW",wpmlNamespace)).addText(orthoCameraOverlapW.toString());

        return overlap;
    }

    // polygon
    public static Element generatePolygon(Element placemark, List<orthoParam> coordinates) {
        Element polygon = placemark.addElement(new QName("Polygon", wpmlNamespace));
        Element outerBoundaryIs = polygon.addElement(new QName("outerBoundaryIs", wpmlNamespace));
        Element linearRing = outerBoundaryIs.addElement(new QName("LinearRing", wpmlNamespace));
        Element coordinatesElement = linearRing.addElement(new QName("coordinates", wpmlNamespace));

        // 将 pointList 中的坐标数据拼接成字符串并设置到 coordinates 元素中
        StringBuilder coordinatesBuilder = new StringBuilder();
        for (orthoParam point : coordinates) {
            Double[] coords = point.getCoordinates();
            coordinatesBuilder.append(coords[0]).append(",").append(coords[1]).append(",").append(coords[2]).append(" ");
        }
        coordinatesElement.setText(coordinatesBuilder.toString().trim());

        return polygon;
    }


    // payload
    public static Element generatePayload(Element Placemark,Integer payloadPositionIndex,String focusMode,String meteringMode,Integer dewarpingEnable,String returnMode,Integer samplingRate,String scanningMode,Integer modelColoringEnable,String[] imageFormat) {
        if(dewarpingEnable != 0 && dewarpingEnable != 1){
            throw new IllegalArgumentException("dewarpingEnable must be 0 or 1");
        }
        if(modelColoringEnable != 0 && modelColoringEnable != 1){
            throw new IllegalArgumentException("modelColoringEnable must be 0 or 1");
        }
        
        Element payloadParam = Placemark.addElement(new QName("payloadParam",wpmlNamespace));
        payloadParam.addElement(new QName("payloadPositionIndex",wpmlNamespace)).addText(payloadPositionIndex.toString());
        payloadParam.addElement(new QName("focusMode",wpmlNamespace)).addText(focusMode);
        payloadParam.addElement(new QName("meteringMode",wpmlNamespace)).addText(meteringMode);
        payloadParam.addElement(new QName("dewarpingEnable",wpmlNamespace)).addText(dewarpingEnable.toString());
        payloadParam.addElement(new QName("returnMode",wpmlNamespace)).addText(returnMode);
        payloadParam.addElement(new QName("samplingRate",wpmlNamespace)).addText(samplingRate.toString());
        payloadParam.addElement(new QName("scanningMode",wpmlNamespace)).addText(scanningMode);
        payloadParam.addElement(new QName("modelColoringEnable",wpmlNamespace)).addText(modelColoringEnable.toString());
        payloadParam.addElement(new QName("imageFormat",wpmlNamespace)).addText(Arrays.toString(imageFormat));

        return payloadParam;
    }
}

