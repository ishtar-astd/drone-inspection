package com.dji.sample.create_route.pointLine.getPointBykmz;

import org.dom4j.Document;
import org.dom4j.io.OutputFormat;
import org.dom4j.io.XMLWriter;
import org.springframework.http.HttpHeaders;
import org.springframework.http.MediaType;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.CrossOrigin;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestMethod;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

import com.dji.sample.create_route.pointLine.getPointBykmz.model.PathRequest;
import com.dji.sample.myutils.KmlForCoordinates;
import com.dji.sample.myutils.KmzKml;
import com.fasterxml.jackson.databind.ObjectMapper;

import java.io.*;
import java.text.SimpleDateFormat;
import java.util.ArrayList;
import java.util.Collection;
import java.util.Date;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

@RestController
// @RequestMapping("${url.wayline.prefix}${url.wayline.version}")
public class CoordinateController {
    // @GetMapping("/workspaces/{workspace_id}/waylines/{wayline_id}/singlePoint")

    @CrossOrigin(origins = "*")
    @RequestMapping(value = "/workspaces/{workspace_id}/waylines/pointList", method = RequestMethod.POST, produces = MediaType.APPLICATION_JSON_VALUE)
    public ResponseEntity<?> Kml(@RequestBody  PathRequest path) throws Exception {
        String filePath = path.getPath();
    // public ResponseEntity<?> Kml(@RequestParam String pathRequest) throws Exception {
        File file = new File(filePath);
        try (InputStream in = new FileInputStream(file)) {
            KmlForCoordinates kml = new KmlForCoordinates();
            Collection<? extends String> coordinatesList = kml.parseXmlWithDom4j(in);
            List<?> list = (List) coordinatesList;
    
            // 打印获取到的坐标值
            System.out.println("获取到的坐标值：");
            for (String coordinates : coordinatesList) {
                System.out.println(coordinates);
            }

            // 将坐标列表转换为JSON字符串
            ObjectMapper objectMapper = new ObjectMapper();
            // 转换后的坐标列表
            List<Map<String, Double>> convertedCoordinatesList = new ArrayList<>();
              // 遍历给定的坐标列表
        for (String coordinates : coordinatesList) {
            // 去除方括号并按逗号分割
            String[] parts = coordinates.substring(1, coordinates.length() - 1).split(",");
            // 将字符串转换为双精度浮点数
            double longitude = Double.parseDouble(parts[0].trim());
            double latitude = Double.parseDouble(parts[1].trim());
            // 统一高度为120
            double height = 120.0;

            // 创建一个包含经度、纬度和高度的Map
            Map<String, Double> coordinate = new HashMap<>();
            coordinate.put("longitude", longitude);
            coordinate.put("latitude", latitude);
            coordinate.put("height", height);

            // 将Map添加到转换后的坐标列表中
            convertedCoordinatesList.add(coordinate);
        }
            String json = objectMapper.writeValueAsString(convertedCoordinatesList);
            // 创建TXT文件并写入JSON字符串
            String txtFilePath = filePath + ".json"; // 假设TXT文件与KML文件同路径
            System.out.println("开始写入TXT文件...");
            // 创建TXT文件并写入JSON字符串
            try (BufferedWriter writer = new BufferedWriter(new FileWriter(txtFilePath))) {
                writer.write(json);
                System.out.println("TXT文件写入完成");
            }
            // 使用 ResponseEntity 返回响应
            return ResponseEntity.ok()
                    .header(HttpHeaders.CONTENT_TYPE, MediaType.APPLICATION_JSON_VALUE)
                    .body(list);
    } catch (FileNotFoundException e) {
        // 文件未找到时返回 404 错误
        return ResponseEntity.notFound().build();
    } catch (Exception e) {
        // 其他异常时返回 500 错误
        return ResponseEntity.internalServerError().build();
    }
    }
}