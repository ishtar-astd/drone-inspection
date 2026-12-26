package com.dji.sample.create_route.obliquePhotogrammetric.ortho;

import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.CrossOrigin;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RestController;
import java.io.StringWriter;
import org.dom4j.Document;
import org.dom4j.DocumentHelper;
import org.dom4j.Element;
import org.dom4j.Namespace;
import org.dom4j.io.OutputFormat;
import org.dom4j.io.XMLWriter;

@RestController
@CrossOrigin(origins = "*")
public class OrthoWPMLController {
    @GetMapping("/orthoWPML")
     public ResponseEntity<String> autoOrthoWpml() {
    // public ResponseEntity<String> autoWpml(@RequestParam Double[] coordinates) {
        try {
            Document document = DocumentHelper.createDocument();
            Element kml = document.addElement("kml","http://www.opengis.net/kml/2.2");
            Namespace wpmlNamespace = new Namespace("wpml", "http://www.dji.com/wpmz/1.0.2");
            kml.addAttribute("xmlns:wpml", wpmlNamespace.getURI());
            Element Document = kml.addElement("Document");

            // 生成missionConfig
            orthoWpml.generateMissConfig(Document, "safely", "goHome", "executeLostAction", "goBack", 30.0, 5.0, 77, 1, 67, 0);
            
            // 生成Folder
            Element Folder = Document.addElement("Folder");
            orthoWpml.generateFolderTemplate(Folder, 0,0, "realTimeFollowSurface",  5.0);  

            Element startActionGroup = Folder.addElement("startActionGroup");
            orthoWpml.generateGimbalRotateActionActuatorFuncParam(startActionGroup, 0, 1, -90.0, 0, 0.0, 1, 0.0,0,10.0);
            orthoWpml.generateHoverActionActuatorFuncParam(startActionGroup, 1, 1.0);
            // 将Document转换为字符串
            StringWriter writer = new StringWriter();
            OutputFormat format = OutputFormat.createPrettyPrint();
            XMLWriter xmlWriter = new XMLWriter(writer, format);
            xmlWriter.write(document);
            xmlWriter.close();

            // 返回WPML字符串
            return ResponseEntity.ok(writer.toString());
        } catch (Exception e) {
            e.printStackTrace();
            return ResponseEntity.internalServerError().build();
        }
    }  
}
