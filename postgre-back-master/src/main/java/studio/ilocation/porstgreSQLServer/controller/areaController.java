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

import studio.ilocation.porstgreSQLServer.entities.areaPoints;
import studio.ilocation.porstgreSQLServer.entities.areaPointsUpdate;

@CrossOrigin(origins = "*")
@RestController
@RequestMapping("/uavRouter")
public class areaController {
    @Autowired
    private studio.ilocation.porstgreSQLServer.service.areaService areaService;
    @RequestMapping(value = "/getArea",method = RequestMethod.GET,produces = "application/json")
        public ResponseEntity<?> getArea(){
        return ResponseEntity
        .ok()
        .contentType(MediaType.APPLICATION_JSON)
        .body(areaService.getAreaList());
    }
    @RequestMapping(value = "/getAreaById/{id}",method = RequestMethod.GET,produces = "application/json")
    public String AreaById(@PathVariable int id)
    {
        return areaService.getAreaById(id);
    }
    @RequestMapping(value = "/deleteAreaById/{id}", method = RequestMethod.DELETE, produces = "application/json")
    public ResponseEntity<String> deleteAreaById(@PathVariable int id) {
        areaService.deleteAreaById(id);
        return ResponseEntity.ok("Area deleted successfully");
    }
    @RequestMapping(value = "/insertNewArea", method = RequestMethod.POST, produces = "application/json")
    public ResponseEntity<Integer> insertArea(@RequestBody areaPoints area) {
        int affectedRows = areaService.insertArea(area);
         if (affectedRows > 0) {
            return ResponseEntity.ok(affectedRows); // 返回受影响的行数
        } else {
            return ResponseEntity.status(HttpStatus.INTERNAL_SERVER_ERROR).body(0); // 插入失败，返回错误状态和0
        }
    }
    @RequestMapping(value = "/updateArea", method = RequestMethod.PUT, produces = "application/json")
    public ResponseEntity<Integer> updateArea(@RequestBody areaPoints area) {
        int affectedRows = areaService.updateArea(area);
        if (affectedRows > 0) {
            return ResponseEntity.ok(affectedRows); // 返回受影响的行数
        } else {
            return ResponseEntity.status(HttpStatus.INTERNAL_SERVER_ERROR).body(0); // 插入失败，返回错误状态和0
        }
    }
    @RequestMapping(value = "/updateAreaCoordinate", method = RequestMethod.PUT, produces = "application/json")
    public ResponseEntity<Integer> updateAreaCoordinate(@RequestBody areaPointsUpdate area) {
        int affectedRows = areaService.updateAreaCoordinate(area);
        if (affectedRows > 0) {
            return ResponseEntity.ok(affectedRows); // 返回受影响的行数
        } else {
            return ResponseEntity.status(HttpStatus.INTERNAL_SERVER_ERROR).body(0); // 插入失败，返回错误状态和0
        }
    }
}
