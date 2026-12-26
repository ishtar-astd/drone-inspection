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

import studio.ilocation.porstgreSQLServer.entities.TDArea;
import studio.ilocation.porstgreSQLServer.service.threeDimensionsAreaService;

@CrossOrigin(origins = "*")
@RestController
@RequestMapping("/TDUavRouter")
public class threeDimensionsController {
    @Autowired
    private threeDimensionsAreaService threeDimensionsAreaService;
    @RequestMapping(value = "/getThreeDimensionsModel",method = RequestMethod.GET,produces = "application/json")
        public ResponseEntity<?> getThreeDimensionsModel(){
        return ResponseEntity
        .ok()
        .contentType(MediaType.APPLICATION_JSON)
        .body(threeDimensionsAreaService.getThreeDimensionsAreaList());
    }

    @RequestMapping(value = "/getThreeDimensionsById/{id}",method = RequestMethod.GET,produces = "application/json")
    public String getThreeDimensionsById(@PathVariable int id) {
        return threeDimensionsAreaService.getThreeDimensionsAreaById(id);
    }

    @RequestMapping(value = "/getTdIntersectArray",method = RequestMethod.GET,produces = "application/json")
    public String getTdIntersectArray() {
        return threeDimensionsAreaService.getTdIntersectArray();
    }

    @RequestMapping(value = "/getTdIntersectArrayById/{id}",method = RequestMethod.GET,produces = "application/json")
    public String getTdIntersectArrayById() {
        return threeDimensionsAreaService.getTdIntersectArrayById();
    }

    @RequestMapping(value = "/deleteTdAreaById/{id}",method = RequestMethod.DELETE)
    public ResponseEntity<?> deleteTdAreaById(@PathVariable int id) {
        threeDimensionsAreaService.deleteTdAreaById(id);
        return ResponseEntity.ok("deleted successfully");
    }

    @RequestMapping(value = "/insertNewTdArea",method = RequestMethod.POST,produces = "application/json")
    public ResponseEntity<?> insertTdArea(@RequestBody TDArea data) {
        int affectedRows = threeDimensionsAreaService.insertTdArea(data);
        if (affectedRows > 0) {
            return ResponseEntity.ok(affectedRows); // 返回受影响的行数
        } else {
            return ResponseEntity.status(HttpStatus.INTERNAL_SERVER_ERROR).body(0); // 插入失败，返回错误状态和0
        }
    }
}
