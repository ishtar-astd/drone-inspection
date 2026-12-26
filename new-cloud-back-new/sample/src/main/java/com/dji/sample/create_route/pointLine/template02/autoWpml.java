package com.dji.sample.create_route.pointLine.template02;

import java.io.StringWriter;
import java.util.Arrays;
import org.dom4j.Document;
import org.dom4j.DocumentHelper;
import org.dom4j.Element;
import org.dom4j.Namespace;
import org.dom4j.io.OutputFormat;
import org.dom4j.io.XMLWriter;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.CrossOrigin;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RestController;

import com.dji.sample.create_route.pointLine.template02.model.WaypointRequest;

@RestController
public class autoWpml {
    @CrossOrigin(origins = "*")
    @PostMapping("/autoWpml")
     public ResponseEntity<String> autoWpml(@RequestBody WaypointRequest request) {
        try {
            // System.out.println("request: " + request);
            Document document = DocumentHelper.createDocument();
            Element kml = document.addElement("kml","http://www.opengis.net/kml/2.2");
            Namespace wpmlNamespace = new Namespace("wpml", "http://www.dji.com/wpmz/1.0.2");
            kml.addAttribute("xmlns:wpml", wpmlNamespace.getURI());
            Element Document = kml.addElement("Document");

            // 生成missionConfig - 使用前端传来的takeOffSecurityHeight和globalTransitionalSpeed，并设置globalRTHHeigh: 全局返航高度为100.0
            DJIWpml.generateMissConfig(Document, "safely", "goHome", "executeLostAction", "goBack",
                    request.getTakeOffSecurityHeight(), request.getGlobalTransitionalSpeed(), 100.0,
                    77, 1, 67, 0);
            
            // 生成Folder - 使用前端传来的autoFlightSpeed
            Element Folder = Document.addElement("Folder");
            // 使用 WGS84 模式以确保每个航点的 executeHeight 被视为绝对高度并写入 WPML
            DJIWpml.generateFolderTemplate(Folder, 0, 0, "WGS84", request.getAutoFlightSpeed());

            // 遍历航点列表
            for (int i = 0; i < request.getWaypoints().size(); i++) {
                WaypointRequest.Waypoint waypoint = request.getWaypoints().get(i);
                // 生成Placemark航点 - 使用三维坐标的前两个元素作为coordinates，第三个元素作为executeHeight，autoFlightSpeed作为waypointSpeed
                Double[] coordinates = waypoint.getCoordinates();
                Double executeHeight = 0.0;
                Double[] point2D = new Double[]{0.0, 0.0};
                if (coordinates != null) {
                    if (coordinates.length >= 2) {
                        point2D = new Double[]{coordinates[0], coordinates[1]};
                    }
                    if (coordinates.length >= 3 && coordinates[2] != null) {
                        executeHeight = coordinates[2];
                    }
                }
                System.out.println("Waypoint index=" + waypoint.getIndex() + ", coordinates=" + Arrays.toString(coordinates) + ", point2D=" + Arrays.toString(point2D) + ", executeHeight=" + executeHeight);

                Element placemark = DJIWpml.generatePlacemark(Folder, point2D, waypoint.getIndex(),
                        executeHeight, request.getAutoFlightSpeed(),
                        "followWayline", "toPointAndStopWithDiscontinuityCurvature", 0.0);
                
                // 当满足isBuildingWayline等于true且为第一个航点时，增加航点动作action
                if (request.isBuildingWayline() != null && request.isBuildingWayline() && i == 0) {
                    // 创建actionGroup
                    Element actionGroup = DJIWpml.generateActionGroup(placemark, 0, waypoint.getIndex(), waypoint.getIndex());
                    
                    // 创建actionTrigger
                    // DJIWpml.generateActionTrigger(actionGroup, "waypointReached");
                    
                    // 创建action - 云台旋转动作
                    Element action = DJIWpml.generateActionSamePart(actionGroup, 0, "gimbalRotate");
                    
                    // 添加云台旋转参数，只使能Yaw转动，角度为90°
                    DJIWpml.generateGimbalRotateActionActuatorFuncParam(action, 0, 
                            0, 0.0,  // Pitch不转动
                            0, 0.0,  // Roll不转动
                            1, 90.0, // Yaw转动90°
                            0);      // 不启用转动时间
                }
            }
            
            // 将Document转换为字符串
            StringWriter writer = new StringWriter();
            OutputFormat format = OutputFormat.createPrettyPrint();
            XMLWriter xmlWriter = new XMLWriter(writer, format);
            xmlWriter.write(document);
            xmlWriter.close();

            // 打印最终生成的WPML字符串以便检查executeHeight值
            System.out.println("Generated WPML: " + writer.toString());

            // 返回WPML字符串
            return ResponseEntity.ok(writer.toString());
        } catch (Exception e) {
            e.printStackTrace();
            return ResponseEntity.internalServerError().build();
        }
    }  
}