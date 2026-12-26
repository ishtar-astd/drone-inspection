package studio.ilocation.porstgreSQLServer.controller;

import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.http.HttpStatus;
import org.springframework.http.MediaType;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.CrossOrigin;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestMethod;
import org.springframework.web.bind.annotation.RestController;

import studio.ilocation.porstgreSQLServer.entities.PointUpdateRequest;
import studio.ilocation.porstgreSQLServer.entities.point;
import org.springframework.web.bind.annotation.RequestParam;


@CrossOrigin(origins = "*")
@RestController
@RequestMapping("/uavRouter")
public class pointController {
    @Autowired
    private studio.ilocation.porstgreSQLServer.service.pointService pointService;
    @RequestMapping(value = "/getPointModel",method = RequestMethod.GET,produces = "application/json")
        public ResponseEntity<?> getPointModel(){
        return ResponseEntity
        .ok()
        .contentType(MediaType.APPLICATION_JSON)
        .body(pointService.queryPoints());
    }
    @RequestMapping(value = "/getPointById/{id}",method = RequestMethod.GET,produces = "application/json")
    public String getPointById(@PathVariable int id) {
        return pointService.queryPointById(id);
    }  
    @RequestMapping(value ="/deletePointById/{id}",method = RequestMethod.DELETE)
    public ResponseEntity<String> deletePointById(@PathVariable int id) {
        pointService.deletePointById(id);
        return ResponseEntity.ok("pointRouter deleted successfully");
    }
    @RequestMapping(value = "/insertPoint",method = RequestMethod.POST)
    public ResponseEntity<Integer> insertPoint(@RequestBody point point) {
        int affectedRows = pointService.insertPoint(point);
        if (affectedRows > 0) {
            return ResponseEntity.ok(affectedRows); // 返回受影响的行数
        } else {
            return ResponseEntity.status(HttpStatus.INTERNAL_SERVER_ERROR).body(0); // 插入失败，返回错误状态和0
        }
    }
    @RequestMapping(value = "/updatePoint",method = RequestMethod.PUT)
    public ResponseEntity<Integer> updatePoint(@RequestBody point point) {
        int affectedRows = pointService.updatePoint(point);
        if (affectedRows > 0) {
            return ResponseEntity.ok(affectedRows); // 返回受影响的行数
        } else {
            return ResponseEntity.status(HttpStatus.INTERNAL_SERVER_ERROR).body(0); // 插入失败，返回错误状态和0
        }
    }
    @RequestMapping(value = "/updateOnlyPoint",method = RequestMethod.PUT)
    public ResponseEntity<Integer> updatePointCoordinate(@RequestBody PointUpdateRequest request) {
        int affectedRows = pointService.updatePointCoordinate(request);
        if (affectedRows > 0) {
            return ResponseEntity.ok(affectedRows); // 返回受影响的行数
        } else {
            return ResponseEntity.status(HttpStatus.INTERNAL_SERVER_ERROR).body(0); // 插入失败，返回错误状态和0
        } 
    }
    
    @RequestMapping(value="/deleteByCoord/{point}", method=RequestMethod.DELETE)
    public ResponseEntity<String> requestMethodName(@PathVariable String point) {
        pointService.deletePointByPoint(point);
        return ResponseEntity.ok("pointRouter deleted successfully");
    }
}
