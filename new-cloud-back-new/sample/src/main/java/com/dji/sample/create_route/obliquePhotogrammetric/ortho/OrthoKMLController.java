package com.dji.sample.create_route.obliquePhotogrammetric.ortho;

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
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RestController;
import com.dji.sample.create_route.obliquePhotogrammetric.ortho.model.orthoParam;

@RestController
public class OrthoKMLController {
    @CrossOrigin(origins = "*")
    @GetMapping(value="/orthoKML")
    public ResponseEntity<String> autoOrthoKml() {
    // public ResponseEntity<String> autoKml(@RequestParam Double[] coordinates) {
        try {
            // // 航线参数修改
            List<orthoParam> pointList = new ArrayList<>();
            pointList.add(new orthoParam(new Double[]{118.5587940884,34.8635802830199,0.0}, 0));
            pointList.add(new orthoParam(new Double[]{118.558792735923,34.8636671191312,0.0}, 1));
            pointList.add(new orthoParam(new Double[]{118.55822031217,34.8636651676493,0.0}, 2));
            pointList.add(new orthoParam(new Double[]{118.5582095706,34.863582710285,0.0}, 3));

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
            orthoKml.generateMissConfig(Document, "safely", "goHome", "executeLostAction", "goBack", 10.0, 30.0,new Double[]{28.717717,115.826576,55.0}, 55.0, 5.0, 77, 1, 67, 0);
            
            // 生成folder
            orthoKml.generateFolderTemplate(Document, "mapping2d", 0, "auto", 5.0);
            Element Placemark = Document.addElement("Placemark");
            orthoKml.generateWaypointTemplate(Placemark,0,1,0,0,0,-45,"distance",90,0,80.0,80.0,0);
            orthoKml.generateOverlap(Placemark,70,70,70,70);
            orthoKml.generatePolygon(Placemark,pointList);
            orthoKml.generatePayload(Placemark,0,"firstPoint","average",0,"singleReturnStrongest",240000,"nonRepetitive",0,new String[]{"visable"});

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
