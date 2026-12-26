package com.dji.sample.create_route.pointLine.getPointBykmz;

import org.dom4j.Document;
import org.dom4j.io.OutputFormat;
import org.dom4j.io.XMLWriter;
import org.springframework.http.HttpHeaders;
import org.springframework.http.MediaType;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.CrossOrigin;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

import com.dji.sample.create_route.pointLine.getPointBykmz.model.PathRequest;
import com.dji.sample.myutils.KmzKml;

import java.io.File;
import java.io.FileOutputStream;
import java.text.SimpleDateFormat;
import java.util.Date;

@RestController
// @RequestMapping("${url.wayline.prefix}${url.wayline.version}")
public class KmzKmlController {
    public static int count = 1;
    public static String getNextFileName(String baseUrl,String extension)
    {
        return baseUrl + count++ + extension;
    }
    @CrossOrigin(origins = "*")
    // @PostMapping("/workspaces/{workspace_id}/waylines/{wayline_id}/kmzKml")
    // workspaces_id e3dea0f5-37f2-4d79-ae58-490af3228069
    // @PostMapping("/workspaces/{workspace_id}/waylines/kmzKml")
    @PostMapping("/workspaces/{workspace_id}/waylines/kmzKml")
    public ResponseEntity<?> KmzKml(@RequestBody  PathRequest path) throws Exception {
        KmzKml kmzKml = new KmzKml();
        Document unzipKmzToKml = kmzKml.unzipKmzToKml();

        SimpleDateFormat sdf = new SimpleDateFormat("yyyyMMddhhmmss");
        Date date = new Date();
        // String fileName = sdf.format(date);
        String filePath = path.getPath();

        String strkmlBaseUrl =  filePath;
        String strkml = getNextFileName(strkmlBaseUrl, ".kml");
        OutputFormat format = OutputFormat.createPrettyPrint();
        format.setEncoding("utf-8");
        try {
            XMLWriter xmlWriter = new XMLWriter(new FileOutputStream(strkml), format);
            xmlWriter.write(unzipKmzToKml);
            xmlWriter.close();
        } catch (Exception e) {
            e.printStackTrace();
            // 处理异常，例如记录日志或返回错误信息
        }
        System.out.println("\n**********************     【KMZ转kml成功】kml路径：       **********************\n"+ strkml);

        return ResponseEntity.ok().header(HttpHeaders.CONTENT_TYPE, MediaType.APPLICATION_XML_VALUE)
                    .body(unzipKmzToKml.asXML());
    }


}