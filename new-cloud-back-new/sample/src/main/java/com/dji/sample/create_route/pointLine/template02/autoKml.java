package com.dji.sample.create_route.pointLine.template02;


import java.io.StringWriter;
import java.util.ArrayList;
import java.util.List;

import org.dom4j.Document;
import org.dom4j.DocumentHelper;
import org.dom4j.Element;
import org.dom4j.Namespace;
import org.dom4j.QName;
import org.dom4j.io.OutputFormat;
import org.dom4j.io.XMLWriter;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.CrossOrigin;
import org.springframework.web.bind.annotation.RestController;

// import com.dji.sample.create_route.pointLine.template02.model.point;
import com.dji.sample.create_route.pointLine.template02.model.WaypointRequest;

import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;

@RestController
public class autoKml {
    @CrossOrigin(origins = "*")
    @PostMapping(value="/autoKml")
    public ResponseEntity<String> autoKml(@RequestBody WaypointRequest request) {
    // public ResponseEntity<String> autoKml(@RequestParam Double[] coordinates) {
        try {
            // // 航线参数修改
            // List<point> pointList = new ArrayList<>();
            // pointList.add(new point(new Double[]{115.826576,28.717717}, 0));
            // pointList.add(new point(new Double[]{115.82318,28.718846}, 1));
            // 固定值
            // System.out.println("request: " + request);
            Double ellipsoidHeight = 25.0; // 南昌市平均值
            Double height = 45.0;
            Integer useGlobalHeight = 1;
            Integer useGlobalSpeed = 1;
            Integer useGlobalHeadingParam = 1;
            Integer useGlobalTurnParam = 1;
            Double gimbalPitchAngle = 0.0;

            Document document = DocumentHelper.createDocument();
            Element kml = document.addElement("kml","http://www.opengis.net/kml/2.2");
            Namespace wpmlNamespace = new Namespace("wpml", "http://www.dji.com/wpmz/1.0.2");
            kml.addAttribute("xmlns:wpml", wpmlNamespace.getURI());
            Element Document = kml.addElement("Document");

            // 添加基础信息
            Document.addElement(new QName("author",wpmlNamespace)).addText("wangyk");
            // 创建时间戳
            Long CreateData = System.currentTimeMillis();
            Document.addElement(new QName("createTime",wpmlNamespace)).addText(CreateData.toString());
            Document.addElement(new QName("updateTime",wpmlNamespace)).addText(CreateData.toString());           
            // 生成missionConfig
            DJIKml.generateMissConfig(Document, "safely", "goHome", "executeLostAction", "goBack",
             request.getTakeOffSecurityHeight(),new Double[]{28.717717,115.826576,55.0}, 55.0, request.getGlobalTransitionalSpeed(), 100.0,
              77, 1, 67, 0);
            
            // 生成Folder
            Element Folder = Document.addElement("Folder");
            DJIKml.generateFolderTemplate(Folder, "waypoint", 0, 5.0);
            DJIKml.generateWaylineCoordinateSysParam(Folder, "WGS84", "EGM96", 45.0, "GPS", 1, 100.0);
            DJIKml.generateGlobalWaypointHeadingParam(Folder, "followWayline", "clockwise");
            DJIKml.generateWaypointTemplate(Folder, 45.0, "usePointSetting", "toPointAndStopWithContinuityCurvature", 0);
        
            // Folder - Placemark
            // // for (point point : pointList) {
            // //     DJIKml.generatePlacemark(Folder, point.getCoordinates(), point.getIndex(), 90.2, 100.0, 1, 1, 1, 1, 0.0);
            // // }
            // for(WaypointRequest.Waypoint waypoint : request.getWaypoints()) {
            //     DJIKml.generatePlacemark(Folder, waypoint.getCoordinates(), waypoint.getIndex(), ellipsoidHeight, height, useGlobalHeight, useGlobalSpeed, useGlobalHeadingParam, useGlobalTurnParam, gimbalPitchAngle);
            // }
            // 模板文件不应把所有实际航点写进去（那由 waylines.wpml 或 WPML 负责）。这里仅写入一个示例 Placemark，
            // 优先使用前端传来的第一个航点作为示例，否则使用默认示例坐标。
            Double[] sampleCoordinates = new Double[]{115.826215, 28.717878};
            Integer sampleIndex = 0;
            if (request.getWaypoints() != null && request.getWaypoints().size() > 0) {
                WaypointRequest.Waypoint first = request.getWaypoints().get(0);
                Double[] coords = first.getCoordinates();
                if (coords != null && coords.length >= 2) {
                    sampleCoordinates = new Double[]{coords[0], coords[1]};
                }
                if (first.getIndex() != null) {
                    sampleIndex = first.getIndex();
                }
            }
            // 生成一个示例 Placemark，仅作为模板示例（不会包含 executeHeight/height 的具体执行值）
             // 将Document转换为字符串
            StringWriter writer = new StringWriter();
            OutputFormat format = OutputFormat.createPrettyPrint();
            XMLWriter xmlWriter = new XMLWriter(writer, format);
            xmlWriter.write(document);
            xmlWriter.close();

            // 返回KML字符串
            return ResponseEntity.ok(writer.toString());
        } catch (Exception e) {
            e.printStackTrace();
            return ResponseEntity.internalServerError().build();
        }
    }  
}
