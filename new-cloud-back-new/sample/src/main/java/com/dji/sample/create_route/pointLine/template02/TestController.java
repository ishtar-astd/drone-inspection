package com.dji.sample.create_route.pointLine.template02;

import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.CrossOrigin;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
@CrossOrigin(origins = "*")
public class TestController {
    @GetMapping(value = "/abc")
    public ResponseEntity<String> autoOrthoKml() {
        return ResponseEntity.ok("Hello World!");
    }
}