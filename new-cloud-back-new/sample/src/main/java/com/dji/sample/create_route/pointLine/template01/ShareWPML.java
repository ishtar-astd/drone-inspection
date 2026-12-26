package com.dji.sample.create_route.pointLine.template01;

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

import java.io.File;
import java.io.FileOutputStream;
import java.io.IOException;
import java.io.StringWriter;

@RestController
public class ShareWPML {

     @CrossOrigin(origins = "*")
     @GetMapping("/generateWpml")
     public ResponseEntity<String> createwpml() {
        try {
            // 创建 document 对象
            Document document = DocumentHelper.createDocument();
            // 创建根节点 kml，并添加命名空间
            Element kml = document.addElement("kml","http://www.opengis.net/kml/2.2");
            Namespace wpmlNamespace = new Namespace("wpml", "http://www.dji.com/wpmz/1.0.2");
            kml.addAttribute("xmlns:wpml", wpmlNamespace.getURI());

            // 创建 Document 节点
            Element documentElement = kml.addElement("Document");

            // Step 1: Setup Mission Configuration
            Element missionConfig = documentElement.addElement(new QName("missionConfig", wpmlNamespace));
            // 飞行到航线的模式，设置为安全模式
            Element flyToWaylineMode = missionConfig.addElement(new QName("flyToWaylineMode", wpmlNamespace)).addText("safely");
            // 飞行结束动作，设置为返航
            Element finishAction = missionConfig.addElement(new QName("finishAction", wpmlNamespace)).addText("goHome");
            // 无人机飞行失控时的行为，这置为继续执行
            Element exitOnRCLost = missionConfig.addElement(new QName("exitOnRCLost", wpmlNamespace)).addText("goContinue");
            // 失控动作，设置为悬停
            Element executeRCLostAction = missionConfig.addElement(new QName("executeRCLostAction", wpmlNamespace)).addText("hover");
            // 安全起飞高度，设置为 20
            Element takeOffSecurityHeight = missionConfig.addElement(new QName("takeOffSecurityHeight", wpmlNamespace)).addText("20");
            // 全局过渡速度，设置为 10
            Element globalTransitionalSpeed = missionConfig.addElement(new QName("globalTransitionalSpeed", wpmlNamespace)).addText("10");

            // Declare drone model with M30
            Element droneInfo = missionConfig.addElement(new QName("droneInfo", wpmlNamespace));
            // 飞行器机型主类型，设置为对应 M30/M30T 的值 67
            Element droneEnumValue = droneInfo.addElement(new QName("droneEnumValue", wpmlNamespace)).addText("67");
            // 具体设备型号，设置为 0
            Element droneSubEnumValue = droneInfo.addElement(new QName("droneSubEnumValue", wpmlNamespace)).addText("0");

            // Declare drone model with M30
            Element payloadInfo = missionConfig.addElement(new QName("payloadInfo", wpmlNamespace));
            // 负载机型主类型，根据注释可以设置为不同的值，这里设置为 52（对应 M30 双光相机）
            Element payloadEnumValue = payloadInfo.addElement(new QName("payloadEnumValue", wpmlNamespace)).addText("52");
            // 负载挂载位置，根据注释可以设置为不同的值，这里设置为 0（飞行器 1 号挂载位置，特定机型对应机身左前方，其它机型对应主云台）
            Element payloadPositionIndex = payloadInfo.addElement(new QName("payloadPositionIndex", wpmlNamespace)).addText("0");

            // Step 2: Setup A Folder for Waypoint Template
            Element folder = documentElement.addElement(new QName("Folder"));
            // 模板 ID，设置为 0
            Element templateId = folder.addElement(new QName("templateId", wpmlNamespace)).addText("0");
            // 执行高度模式，设置为 WGS84
            Element executeHeightMode = folder.addElement(new QName("executeHeightMode", wpmlNamespace)).addText("WGS84");
            // 航线 ID，设置为 0
            Element waylineId = folder.addElement(new QName("waylineId", wpmlNamespace)).addText("0");
            // 自动飞行速度，设置为 10
            Element autoFlightSpeed = folder.addElement(new QName("autoFlightSpeed", wpmlNamespace)).addText("10");

            // Placemark 1
            Element placemark1 = folder.addElement(new QName("Placemark"));
            Element point1 = placemark1.addElement(new QName("Point"));
            // 经纬度和高度，这里是动态生成的部分
            Element coordinates1 = point1.addElement(new QName("coordinates")).addText("115.826215,28.717878");
            // 索引，设置为 0
            Element index1 = placemark1.addElement(new QName("index", wpmlNamespace)).addText("0");
            // 执行高度，设置为 116.57
            Element executeHeight1 = placemark1.addElement(new QName("executeHeight", wpmlNamespace)).addText("116.57");
            // 航点速度，设置为 10
            Element waypointSpeed1 = placemark1.addElement(new QName("waypointSpeed", wpmlNamespace)).addText("10");

            Element waypointHeadingParam1 = placemark1.addElement(new QName("waypointHeadingParam", wpmlNamespace));
            // 航点偏航模式，设置为跟随航线
            Element waypointHeadingMode1 = waypointHeadingParam1.addElement(new QName("waypointHeadingMode", wpmlNamespace)).addText("followWayline");

            Element waypointTurnParam1 = placemark1.addElement(new QName("waypointTurnParam", wpmlNamespace));
            // 航点转弯模式，设置为直线飞行到点停且不连续曲率
            Element waypointTurnMode1 = waypointTurnParam1.addElement(new QName("waypointTurnMode", wpmlNamespace)).addText("toPointAndStopWithDiscontinuityCurvature");
            // 航点转弯阻尼距离，设置为 0
            Element waypointTurnDampingDist1 = waypointTurnParam1.addElement(new QName("waypointTurnDampingDist", wpmlNamespace)).addText("0");

            // Action group for placemark 1
            Element actionGroup1 = placemark1.addElement(new QName("actionGroup", wpmlNamespace));
            // 动作组 ID，设置为 0
            Element actionGroupId1 = actionGroup1.addElement(new QName("actionGroupId", wpmlNamespace)).addText("0");
            // 动作组起始索引，设置为 1
            Element actionGroupStartIndex1 = actionGroup1.addElement(new QName("actionGroupStartIndex", wpmlNamespace)).addText("1");
            // 动作组结束索引，设置为 1
            Element actionGroupEndIndex1 = actionGroup1.addElement(new QName("actionGroupEndIndex", wpmlNamespace)).addText("1");
            // 动作执行模式，设置为顺序执行
            Element actionGroupMode1 = actionGroup1.addElement(new QName("actionGroupMode", wpmlNamespace)).addText("sequence");

            Element actionTrigger1 = actionGroup1.addElement(new QName("actionTrigger", wpmlNamespace));
            // 动作触发类型，设置为到达航点时触发
            Element actionTriggerType1 = actionTrigger1.addElement(new QName("actionTriggerType", wpmlNamespace)).addText("reachPoint");

            // First action: rotate gimbal
            Element action1 = actionGroup1.addElement(new QName("action", wpmlNamespace));
            // 动作 ID，设置为 0
            Element actionId1 = action1.addElement(new QName("actionId", wpmlNamespace)).addText("0");
            // 动作执行器函数，设置为云台旋转
            Element actionActuatorFunc1 = action1.addElement(new QName("actionActuatorFunc", wpmlNamespace)).addText("gimbalRotate");

            Element actionActuatorFuncParam1 = action1.addElement(new QName("actionActuatorFuncParam", wpmlNamespace));
            // 云台旋转模式，设置为绝对角度
            Element gimbalRotateMode1 = actionActuatorFuncParam1.addElement(new QName("gimbalRotateMode", wpmlNamespace)).addText("absoluteAngle");
            // 俯仰旋转启用，设置为 0（不启用）
            Element gimbalPitchRotateEnable1 = actionActuatorFuncParam1.addElement(new QName("gimbalPitchRotateEnable", wpmlNamespace)).addText("0");
            // 俯仰旋转角度，设置为 0
            Element gimbalPitchRotateAngle1 = actionActuatorFuncParam1.addElement(new QName("gimbalPitchRotateAngle", wpmlNamespace)).addText("0");
            // 横滚旋转启用，设置为 0（不启用）
            Element gimbalRollRotateEnable1 = actionActuatorFuncParam1.addElement(new QName("gimbalRollRotateEnable", wpmlNamespace)).addText("0");
            // 横滚旋转角度，设置为 0
            Element gimbalRollRotateAngle1 = actionActuatorFuncParam1.addElement(new QName("gimbalRollRotateAngle", wpmlNamespace)).addText("0");
            // 偏航旋转启用，设置为 1（启用）
            Element gimbalYawRotateEnable1 = actionActuatorFuncParam1.addElement(new QName("gimbalYawRotateEnable", wpmlNamespace)).addText("1");
            // 偏航旋转角度，设置为 30
            Element gimbalYawRotateAngle1 = actionActuatorFuncParam1.addElement(new QName("gimbalYawRotateAngle", wpmlNamespace)).addText("30");
            // 云台旋转时间启用，设置为 0（不启用）
            Element gimbalRotateTimeEnable1 = actionActuatorFuncParam1.addElement(new QName("gimbalRotateTimeEnable", wpmlNamespace)).addText("0");
            // 云台旋转时间，设置为 0
            Element gimbalRotateTime1 = actionActuatorFuncParam1.addElement(new QName("gimbalRotateTime", wpmlNamespace)).addText("0");
            // 负载挂载位置，设置为 0
            Element payloadPositionIndex1 = actionActuatorFuncParam1.addElement(new QName("payloadPositionIndex", wpmlNamespace)).addText("0");

            // Second action: take photo
            Element action2 = actionGroup1.addElement(new QName("action", wpmlNamespace));
            // 动作 ID，设置为 1
            Element actionId2 = action2.addElement(new QName("actionId", wpmlNamespace)).addText("1");
            // 动作执行器函数，设置为拍照
            Element actionActuatorFunc2 = action2.addElement(new QName("actionActuatorFunc", wpmlNamespace)).addText("takePhoto");

            Element actionActuatorFuncParam2 = action2.addElement(new QName("actionActuatorFuncParam", wpmlNamespace));
            // 文件后缀，设置为 point1
            Element fileSuffix2 = actionActuatorFuncParam2.addElement(new QName("fileSuffix", wpmlNamespace)).addText("point1");
            // 负载挂载位置，设置为 0
            Element payloadPositionIndex2 = actionActuatorFuncParam2.addElement(new QName("payloadPositionIndex", wpmlNamespace)).addText("0");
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