package com.dji.sample.create_route.pointLine.template01;

import java.io.StringWriter;

import org.dom4j.Document;
import org.dom4j.DocumentHelper;
import org.dom4j.Element;
import org.dom4j.Namespace;
import org.dom4j.QName;
import org.dom4j.io.OutputFormat;
import org.dom4j.io.XMLWriter;
import org.springframework.http.HttpHeaders;
import org.springframework.http.MediaType;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.CrossOrigin;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RestController;

import com.dji.sample.create_route.sametemplate.sameTemplate;

@RestController
public class MyKML {
    @CrossOrigin(origins = "*")
    @GetMapping("/KML")
     public ResponseEntity<String> createkml() {
        try {
            // 创建document对象
            Document document = DocumentHelper.createDocument();
            // 创建根节点kml，并添加命名空间
            Element kml = document.addElement("kml","http://www.opengis.net/kml/2.2");
            Namespace wpmlNamespace = new Namespace("wpml", "http://www.dji.com/wpmz/1.0.2");
            kml.addAttribute("xmlns:wpml", wpmlNamespace.getURI());
            // -----------------创建信息-----------------
                // 使用命名空间创建元素
            Namespace wpmlNameSpace = new Namespace("wpml", "http://www.dji.com/wpmz/1.0.2");
                     // 创建 Document 节点
            Element documentElement = kml.addElement("Document");
                // 添加作者信息
            Element author = documentElement.addElement(new QName("author",wpmlNameSpace)).addText("WangYK");
                // 添加创建时间
            Element createTime = documentElement.addElement(new QName("createTime",wpmlNameSpace)).addText("1637600807044");// 用实时时间戳替换
                // 添加任务信息
            Element updateTime = documentElement.addElement(new QName("updateTime",wpmlNameSpace)).addText("1637600875837");// 用实时时间戳替换
        
            // -----------------任务信息-----------------
               // 创建 missionConfig 节点
          Element missionConfig = documentElement.addElement(new QName("missionConfig", wpmlNameSpace));
               // 添加无人机飞行模式
          Element flyToWayLineMode = missionConfig.addElement(new QName("flyToWayLineMode", wpmlNameSpace)).addText("safely");// 安全飞行模式
               // 添加飞行结束动作
          Element finishAction = missionConfig.addElement(new QName("finishAction", wpmlNameSpace)).addText("goHome");// 返航
               // 添加无人机飞行失控是否继续执行航线
          Element exitOnRCLost = missionConfig.addElement(new QName("exitOnRCLost", wpmlNameSpace)).addText("executeLostAction");// 退出航线，执行失控动作
               // 失控动作
          Element executeRCLostAction = missionConfig.addElement(new QName("executeRCLostAction", wpmlNameSpace)).addText("goHome");// 返航
               // 安全起飞高度
          Element takeOffSecurityHeight = missionConfig.addElement(new QName("takeOffSecurityHeight", wpmlNameSpace)).addText("50");// 50m
               // 参考起飞点
          Element takeOffRefPoint = missionConfig.addElement(new QName("takeOffRefPoint", wpmlNameSpace)).addText("115.826215,28.717878,100");// 经度，纬度，高度
               // 参考起飞点海拔高度
          Element takeOffRefPointAGLHeight = missionConfig.addElement(new QName("takeOffRefPointAGLHeight", wpmlNameSpace)).addText("35");// 35m
               // 全局航线过渡速度
          Element globalTransitionalSpeed = missionConfig.addElement(new QName("globalTransitionalSpeed", wpmlNameSpace)).addText("8");// 8m/s
               // 创建 missionConfig 的子节点 droneInfo
          Element droneInfo = missionConfig.addElement(new QName("droneInfo", wpmlNameSpace));
        //        // 无人机型号类型
        //   Element droneEnumValue = droneInfo.addElement(new QName("droneEnumValue", wpmlNameSpace)).addText("77");// 77（机型：M3E/M3T/M3M）,91（机型：M3D/M3TD）
        //           // 具体设备型号
        //           // 当“飞行器机型主类型“为”77（机型：M3E/M3T/M3M）“时：0（机型：M3E）1（机型：M3T）2（机型：M3M）
        //           // 当“飞行器机型主类型“为”91（机型：M3D/M3TD）“时：0（机型：M3D）1（机型：M3TD ）
        //   Element droneSubEnumValue = droneInfo.addElement(new QName("droneSubEnumValue", wpmlNameSpace)).addText("2");
        sameTemplate.generateDroneInfo(missionConfig,77,2,wpmlNameSpace);
        
        // 创建 missionConfig 的子节点 payloadInfo
          Element payloadInfo = missionConfig.addElement(new QName("payloadInfo", wpmlNameSpace));
        //        // 负载机型主类型
        //   Element payloadEnumValue = payloadInfo.addElement(new QName("payloadEnumValue", wpmlNameSpace)).addText("68");// 42（H20）43（H20T）52（M30双光相机）53（M30T三光相机）61（H20N）66（Mavic 3E 相机）67（Mavic 3T 相机）68（Mavic 3M 相机）80（Matrice 3D 相机）81（Matrice 3TD 相机）65534（PSDK 负载）82（H30）83
        //        // 负载位置
        //        //0：飞行器1号挂载位置。M300 RTK，M350 RTK机型，对应机身左前方。其它机型，对应主云台。
        //        //1：飞行器2号挂载位置。M300 RTK，M350 RTK机型，对应机身右前方。
        //        //2：飞行器3号挂载位置。M300 RTK，M350 RTK机型，对应机身上方。
        //   Element payloadPositionIndex = payloadInfo.addElement(new QName("payloadPositionIndex", wpmlNameSpace)).addText("0");
        sameTemplate.generatePayloadInfo(payloadInfo,68,0,wpmlNameSpace);
                    // -----------------模板信息-----------------
           // 创建 Folder 节点
           Element folder = kml.addElement(new QName("Folder"));

           // 添加模板类型
           Element templateType = folder.addElement(new QName("templateType", wpmlNameSpace)).addText("waypoint");

           // 模板 ID,在一个kmz文件内该ID唯一。建议从0开始单调连续递增。
           // 在template.kml和waylines.wpml文件中，将使用该id将模板与所生成的可执行航线进行关联。
           Element templateId = folder.addElement(new QName("templateId", wpmlNameSpace)).addText("0");

           // 坐标系参数
           Element waylineCoordinateSysParam = folder.addElement(new QName("waylineCoordinateSysParam", wpmlNameSpace));
           Element coordinateMode = waylineCoordinateSysParam.addElement(new QName("coordinateMode", wpmlNameSpace)).addText("WGS84");
           Element heightMode = waylineCoordinateSysParam.addElement(new QName("heightMode", wpmlNameSpace)).addText("EGM96");
           //  飞行器离被摄面高度（相对地面高）* 注：仅适用于模板类型mapping2d，mapping3d，mappingStrip
           Element globalShootHeight = waylineCoordinateSysParam.addElement(new QName("globalShootHeight", wpmlNameSpace)).addText("50");
           Element positioningType = waylineCoordinateSysParam.addElement(new QName("positioningType", wpmlNameSpace)).addText("GPS");
           // 是否开启仿地飞行,0不开启，1开启
           Element surfaceFollowModeEnable = waylineCoordinateSysParam.addElement(new QName("surfaceFollowModeEnable", wpmlNameSpace)).addText("1");
           Element surfaceRelativeHeight = waylineCoordinateSysParam.addElement(new QName("surfaceRelativeHeight", wpmlNameSpace)).addText("100");

           // 自动飞行速度
           Element autoFlightSpeed = folder.addElement(new QName("autoFlightSpeed", wpmlNameSpace)).addText("7");

           // 云台俯仰模式
           Element gimbalPitchMode = folder.addElement(new QName("gimbalPitchMode", wpmlNameSpace)).addText("usePointSetting");

           // 全局偏航角模式参数
        //  Element globalWaypointHeadingParam = folder.addElement(new QName("globalWaypointHeadingParam", wpmlNameSpace));
        //    Element waypointHeadingMode = globalWaypointHeadingParam.addElement(new QName("waypointHeadingMode", wpmlNameSpace)).addText("followWayline");
        //    // 飞行器偏航角度
        //    Element waypointHeadingAngle = globalWaypointHeadingParam.addElement(new QName("waypointHeadingAngle", wpmlNameSpace)).addText("45");
        //    Element waypointPoiPoint = globalWaypointHeadingParam.addElement(new QName("waypointPoiPoint", wpmlNameSpace)).addText("24.323345,116.324532,31.000000");
        //    // 飞行器偏航角转动方向
        //    /*
        //    clockwise：顺时针旋转飞行器偏航角
        //    counterClockwise：逆时针旋转飞行器偏航角
        //    followBadArc：沿最短路径旋转飞行器偏航角
        //     */
        //    Element waypointHeadingPathMode = globalWaypointHeadingParam.addElement(new QName("waypointHeadingPathMode", wpmlNameSpace)).addText("clockwise");
            sameTemplate.generateGlobalWaypointHeadingParam(folder,"followWayline",45.0,"24.323345,116.324532,31.000000","clockwise",wpmlNameSpace);
           // 全局航点类型（全局航点转弯模式）
           /*coordinateTurn：协调转弯，不过点，提前转弯
             toPointAndStopWithDiscontinuityCurvature：直线飞行，飞行器到点停
             toPointAndStopWithContinuityCurvature：曲线飞行，飞行器到点停
             toPointAndPassWithContinuityCurvature：曲线飞行，飞行器过点不停 -->
           */
           Element globalWaypointTurnMode = folder.addElement(new QName("globalWaypointTurnMode", wpmlNameSpace)).addText("toPointAndStopWithDiscontinuityCurvature");

           // 全局航段轨迹是否尽量贴合直线
           // 0：航段轨迹全程为曲线 1：航段轨迹尽量贴合两点连线
           Element globalUseStraightLine = folder.addElement(new QName("globalUseStraightLine", wpmlNameSpace)).addText("0");

           // 创建第一个 Placemark
           Element placemark1 = folder.addElement(new QName("Placemark"));
           Element point1 = placemark1.addElement(new QName("Point"));
           Element index1 = placemark1.addElement(new QName("index", wpmlNameSpace)).addText("0");
           Element ellipsoidHeight1 = placemark1.addElement(new QName("ellipsoidHeight", wpmlNameSpace)).addText("90.2");
           Element height1 = placemark1.addElement(new QName("height", wpmlNameSpace)).addText("100");
           // 0：不使用全局设置；1：使用全局设置
           Element useGlobalHeight1 = placemark1.addElement(new QName("useGlobalHeight", wpmlNameSpace)).addText("1");
           Element useGlobalSpeed1 = placemark1.addElement(new QName("useGlobalSpeed", wpmlNameSpace)).addText("1");
           Element useGlobalHeadingParam1 = placemark1.addElement(new QName("useGlobalHeadingParam", wpmlNameSpace)).addText("1");
           Element useGlobalTurnParam1 = placemark1.addElement(new QName("useGlobalTurnParam", wpmlNameSpace)).addText("1");
           Element gimbalPitchAngle1 = placemark1.addElement(new QName("gimbalPitchAngle", wpmlNameSpace)).addText("0");
           Element actionGroup1 = sameTemplate.generateActionGroup(placemark1,0,1,1,"sequence",wpmlNameSpace);
           Element actionTrigger1 = sameTemplate.generateActionTrigger(actionGroup1,"multipleTiming",10.0,wpmlNameSpace);
           Element action1 = sameTemplate.generateAction(actionGroup1,0,"takePhoto",wpmlNameSpace);
           Element actionActuatorFuncParam1 = sameTemplate.generateActionActuatorFuncParam(action1, 77, 0, "png", null, false, wpmlNameSpace);
           Element coordinates1 = point1.addElement(new QName("coordinates")).addText("115.826215,28.717878");
           //    // 创建第一个 Placemark 的 actionGroup
        //    Element actionGroup1 = placemark1.addElement(new QName("actionGroup", wpmlNameSpace));
        //    Element actionGroupId1 = actionGroup1.addElement(new QName("actionGroupId", wpmlNameSpace)).addText("0");
        //    Element actionGroupStartIndex1 = actionGroup1.addElement(new QName("actionGroupStartIndex", wpmlNameSpace)).addText("1");
        //    Element actionGroupEndIndex1 = actionGroup1.addElement(new QName("actionGroupEndIndex", wpmlNameSpace)).addText("1");
        //    // 动作执行模式
        //    // sequence：串行执行。即动作组内的动作依次按顺序执行。
        //    Element actionGroupMode1 = actionGroup1.addElement(new QName("actionGroupMode", wpmlNameSpace)).addText("sequence");
        //    Element actionTrigger1 = actionGroup1.addElement(new QName("actionTrigger", wpmlNameSpace));
        //    /*
        //     reachPoint：到达航点时执行
        //     betweenAdjacentPoints：航段触发，均匀转云台
        //     multipleTiming：等时触发
        //     multipleDistance：等距触发
        // * 注：“betweenAdjacentPoints”需配合动作"gimbalEvenlyRotate"使用，
        //       “multipleTiming” 配合动作 “takePhoto” 即可实现等时间隔拍照，
        //       “multipleDistance” 配合动作 “takePhoto” 即可实现等距离间隔拍照。
        //     */
        //    Element actionTriggerType1 = actionTrigger1.addElement(new QName("actionTriggerType", wpmlNameSpace)).addText("reachPoint");

        //    // 第一个 action：rotate gimbal
        //    Element action1 = actionGroup1.addElement(new QName("action", wpmlNameSpace));
        //    Element actionId1 = action1.addElement(new QName("actionId", wpmlNameSpace)).addText("0");
        //    Element actionActuatorFunc1 = action1.addElement(new QName("actionActuatorFunc", wpmlNameSpace)).addText("gimbalRotate");
           // 云台旋转模式
           // absoluteAngle：绝对角度，相对于正北方的角度
           Element gimbalRotateMode1 = actionActuatorFuncParam1.addElement(new QName("gimbalRotateMode", wpmlNameSpace)).addText("absoluteAngle");
           // 0不能/1能
           Element gimbalPitchRotateEnable1 = actionActuatorFuncParam1.addElement(new QName("gimbalPitchRotateEnable", wpmlNameSpace)).addText("0");
           Element gimbalPitchRotateAngle1 = actionActuatorFuncParam1.addElement(new QName("gimbalPitchRotateAngle", wpmlNameSpace)).addText("0");
           
           Element gimbalRollRotateEnable1 = actionActuatorFuncParam1.addElement(new QName("gimbalRollRotateEnable", wpmlNameSpace)).addText("0");
           Element gimbalRollRotateAngle1 = actionActuatorFuncParam1.addElement(new QName("gimbalRollRotateAngle", wpmlNameSpace)).addText("0");
           
           Element gimbalYawRotateEnable1 = actionActuatorFuncParam1.addElement(new QName("gimbalYawRotateEnable", wpmlNameSpace)).addText("1");
           Element gimbalYawRotateAngle1 = actionActuatorFuncParam1.addElement(new QName("gimbalYawRotateAngle", wpmlNameSpace)).addText("30");
           
           Element gimbalRotateTimeEnable1 = actionActuatorFuncParam1.addElement(new QName("gimbalRotateTimeEnable", wpmlNameSpace)).addText("0");
           Element gimbalRotateTime1 = actionActuatorFuncParam1.addElement(new QName("gimbalRotateTime", wpmlNameSpace)).addText("0");
           Element payloadPositionIndex1 = actionActuatorFuncParam1.addElement(new QName("payloadPositionIndex", wpmlNameSpace)).addText("0");

            // 设置生成xml的格式
            OutputFormat format = OutputFormat.createPrettyPrint();
            format.setEncoding("UTF-8");

            // 将Document对象转换为XML格式的字符串
            StringWriter writer = new StringWriter();
            XMLWriter xmlWriter = new XMLWriter(writer, format);
            xmlWriter.write(document);
            xmlWriter.close();

            // 将XML字符串作为HTTP响应返回
            String xmlString = writer.toString();
            return ResponseEntity.ok()
                    .header(HttpHeaders.CONTENT_TYPE, MediaType.APPLICATION_XML_VALUE)
                    .body(xmlString);
        } catch (Exception e) {
            e.printStackTrace();
            return ResponseEntity.internalServerError().build();
        }
    }
}
