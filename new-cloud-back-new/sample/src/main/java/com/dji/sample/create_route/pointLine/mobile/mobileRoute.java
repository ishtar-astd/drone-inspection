// package com.dji.sample.create_route.pointLine.mobile;

// import org.dom4j.Document;
// import org.dom4j.DocumentHelper;
// import org.dom4j.Element;
// import org.dom4j.Namespace;
// import org.dom4j.QName;
// import org.dom4j.io.OutputFormat;
// import org.dom4j.io.XMLWriter;
// import org.springframework.core.io.Resource;
// import org.springframework.core.io.UrlResource;
// import org.springframework.http.HttpHeaders;
// import org.springframework.http.ResponseEntity;
// import org.springframework.web.bind.annotation.CrossOrigin;
// import org.springframework.web.bind.annotation.PostMapping;
// import org.springframework.web.bind.annotation.RequestBody;
// import com.dji.sample.create_route.pointLine.mobile.gdalComponent;

// import org.springframework.web.bind.annotation.RestController;

// import com.dji.sample.create_route.pointLine.mobile.model.WaypointRequest;
// import com.dji.sample.create_route.pointLine.template02.DJIKml;
// import com.dji.sample.create_route.pointLine.template02.DJIWpml;
// // import com.dji.sample.create_route.pointLine.template02.model.WaypointRequest;

// import java.io.*;
// import java.util.zip.ZipEntry;
// import java.util.zip.ZipOutputStream;

// import org.springframework.core.io.FileSystemResource;

// import java.util.concurrent.atomic.AtomicInteger;
// @RestController
// public class mobileRoute {
//     private static AtomicInteger fileCounter = new AtomicInteger(1); 
//     // 航线文件压缩
//     public void createKmzFile(String kmlContent, String wpmlContent, String outputFilePath) throws IOException {
//         File kmzFile = new File(outputFilePath);
//         try (ZipOutputStream zos = new ZipOutputStream(new FileOutputStream(kmzFile))) {
//             // 添加KML文件到ZIP
//             ZipEntry kmlEntry = new ZipEntry("template.kml");
//             zos.putNextEntry(kmlEntry);
//             zos.write(kmlContent.getBytes());
//             zos.closeEntry();

//             // 添加WPML文件到ZIP
//             ZipEntry wpmlEntry = new ZipEntry("waylines.wpml");
//             zos.putNextEntry(wpmlEntry);
//             zos.write(wpmlContent.getBytes());
//             zos.closeEntry();
//         }
//     }

//     @CrossOrigin(origins = "*")
//     @PostMapping("/mobile/pointToPoint")
//     public ResponseEntity<Resource> pointToPoint(@RequestBody WaypointRequest request) {
//         try{  
//             // kml生成
//             // Double ellipsoidHeight = 90.2;
//             Integer useGlobalHeight = 1;
//             Integer useGlobalSpeed = 1;
//             Integer useGlobalHeadingParam = 1;
//             Integer useGlobalTurnParam = 1;
//             Double gimbalPitchAngle = 0.0;

//             Document document = DocumentHelper.createDocument();
//             Element kml = document.addElement("kml","http://www.opengis.net/kml/2.2");
//             Namespace wpmlNamespace = new Namespace("wpml", "http://www.dji.com/wpmz/1.0.2");
//             kml.addAttribute("xmlns:wpml", wpmlNamespace.getURI());
//             Element Document = kml.addElement("Document");

//             // 添加基础信息
//             Document.addElement(new QName("author",wpmlNamespace)).addText("wangyk");
//             // 创建时间戳
//             Long CreateData = System.currentTimeMillis();
//             Document.addElement(new QName("createTime",wpmlNamespace)).addText(CreateData.toString());
//             Document.addElement(new QName("updateTime",wpmlNamespace)).addText(CreateData.toString());
//             // 生成missionConfig
//             DJIKml.generateMissConfig(Document, "safely", "goHome", "executeLostAction", "goBack", 8.0, 20.0,new Double[]{28.717717,115.826576,55.0}, 55.0, 5.0, 89, 0, 67, 0);
            
//             // 生成Folder
//             Element Folder = Document.addElement("Folder");
//             DJIKml.generateFolderTemplate(Folder, "waypoint", 0, 5.0);
//             DJIKml.generateWaylineCoordinateSysParam(Folder, "WGS84", "EGM96", 50.0, "GPS", 1, 100.0);
//             DJIKml.generateGlobalWaypointHeadingParam(Folder, "followWayline", "clockwise");
//             DJIKml.generateWaypointTemplate(Folder, 55.0, "usePointSetting", "toPointAndStopWithContinuityCurvature", 0);
        
//             for(WaypointRequest.Waypoint waypoint : request.getWaypoints()) {
//                 System.out.println("Relative Height: " + waypoint.getHeight());
//                 if(waypoint == null){System.out.println("waypoint is null");}
//                 if(waypoint.getCoordinates() == null){System.out.println("coordinates is null");}
//                 if(waypoint.getIndex() == null){System.out.println("index is null");}
//                 if(waypoint.getHeight() == null){System.out.println("relativeHeight is null");}
//                 Double[] coordinates = waypoint.getCoordinates();
//                 Double ellipsoidHeight = gdalComponent.getElevation(coordinates[0], coordinates[1]);
//                 System.out.println(ellipsoidHeight);
//                 Element Placemark = DJIKml.generatePlacemark(Folder, waypoint.getCoordinates(), waypoint.getIndex(), ellipsoidHeight, waypoint.getHeight(), useGlobalHeight, useGlobalSpeed, useGlobalHeadingParam, useGlobalTurnParam, gimbalPitchAngle);
//                 if(waypoint.getIndex() == 1){
//                     Element actionGroup =  DJIKml.generateActionGroup(Placemark,0,1,1);
//                     Element action0 = DJIKml.generateActionSamePart(actionGroup,0,"gimbalRotate");
//                     DJIKml.generateGimbalRotateActionActuatorFuncParam(action0,0,1,-65.0,0,0.0,0,0.0,0);
//                     Element action1 = DJIKml.generateActionSamePart(actionGroup,1,"takePhoto");
//                     DJIKml.generatePhotoActionActuatorFuncParam(action1,0,"point1");
//                 }
//             }
//              // 将Document转换为字符串
//             StringWriter writer = new StringWriter();
//             OutputFormat format = OutputFormat.createPrettyPrint();
//             XMLWriter xmlWriter = new XMLWriter(writer, format);
//             xmlWriter.write(document);
//             xmlWriter.close();
//             String kmlContent = writer.toString();

//             // wpml生成
//             Document wpmlDocument = DocumentHelper.createDocument();
//             Element wpmlOfKml = wpmlDocument.addElement("kml","http://www.opengis.net/kml/2.2");
//             wpmlOfKml.addAttribute("xmlns:wpml", wpmlNamespace.getURI());
//             Element wpmldocument = wpmlOfKml.addElement("Document");

//             // 生成missionConfig
//             DJIWpml.generateMissConfig(wpmldocument, "safely", "goHome", "executeLostAction", "goBack", 20.0, 5.0, 89, 0, 67, 0);
            
//             // 生成Folder
//             Element wpmlFolder = wpmldocument.addElement("Folder");
//             DJIWpml.generateFolderTemplate(wpmlFolder, 0,0, "WGS84",  5.0);  
//             // Folder - Placemark
//             for (WaypointRequest.Waypoint waypoint : request.getWaypoints()) {
//                 System.out.println("Relative Height: " + waypoint.getHeight());
//                 if(waypoint == null){System.out.println("waypoint is null");}
//                 if(waypoint.getCoordinates() == null){System.out.println("coordinates is null");}
//                 if(waypoint.getIndex() == null){System.out.println("index is null");}
//                 if(waypoint.getHeight() == null){System.out.println("relativeHeight is null");}
//                 Element wpmlPlacemark = DJIWpml.generatePlacemark(wpmlFolder, waypoint.getCoordinates(), waypoint.getIndex(), waypoint.getHeight(), 5.0, "followWayline", "toPointAndStopWithDiscontinuityCurvature", 0.0);
//                 if(waypoint.getIndex() == 1){
//                     Element wpmlActionGroup =  DJIWpml.generateActionGroup(wpmlPlacemark,0,1,1);
//                     Element wpmlAction0 = DJIWpml.generateActionSamePart(wpmlActionGroup,0,"gimbalRotate");
//                     DJIWpml.generateGimbalRotateActionActuatorFuncParam(wpmlAction0,0,1,-65.0,0,0.0,0,0.0,0);
//                     Element wpmlAction1 = DJIWpml.generateActionSamePart(wpmlActionGroup,1,"takePhoto");
//                     DJIWpml.generatePhotoActionActuatorFuncParam(wpmlAction1,0,"point1");
//                 }
//             }
//             // 将Document转换为字符串
//             StringWriter wpmlWriter = new StringWriter();
//             OutputFormat wpmlFormat = OutputFormat.createPrettyPrint();
//             XMLWriter wpmlOfXmlWriter = new XMLWriter(wpmlWriter, wpmlFormat);
//             wpmlOfXmlWriter.write(wpmlDocument);
//             wpmlOfXmlWriter.close();
//             String wpmlContent = wpmlWriter.toString();
//             // 使用计数器生成文件名和路径
//             String fileName = "mobileRoute" + fileCounter.incrementAndGet() + ".kmz"; // 文件名后跟计数器
//             String outputFilePath = "C:\\Users\\wyk31\\Desktop\\waylines\\mobile\\" + fileName; // 文件路径

//             // 调用方法创建KMZ文件
//             createKmzFile(kmlContent, wpmlContent, outputFilePath);

//             // 创建Resource对象
//             Resource resource = new FileSystemResource(outputFilePath);
//             if (resource.exists() || resource.isReadable()) {
//                 return ResponseEntity.ok()
//                         .header(HttpHeaders.CONTENT_DISPOSITION, "attachment; filename=" + fileName)
//                         .body(resource);
//             } else {
//                 return ResponseEntity.internalServerError().build();
//             }
//             } catch (Exception e) {
//                 e.printStackTrace();
//                 return ResponseEntity.internalServerError().build();
//             }
//     }
// }   
