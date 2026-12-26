package studio.ilocation.porstgreSQLServer.controller;

import java.util.List;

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

import studio.ilocation.porstgreSQLServer.entities.historyPoint;

@CrossOrigin(origins = "*")
@RestController
@RequestMapping("/uavRouter")
public class historyController {
    @Autowired
    private studio.ilocation.porstgreSQLServer.service.historyPointService historyPointService;
    @RequestMapping(value = "/getHistoryPoints",method = RequestMethod.GET,produces = "application/json")
    public ResponseEntity<List<historyPoint>> getHistory(){
        return ResponseEntity
        .ok()
        .contentType(MediaType.APPLICATION_JSON)
        .body(historyPointService.getHistoryPointList());
    }
    @RequestMapping(value = "/getHistoryPointsById/{id}",method = RequestMethod.GET,produces = "application/json")
    public historyPoint HistoryById(@PathVariable int id)
    {
        return historyPointService.getHistoryPointById(id);
    }
    @RequestMapping(value = "/deleteHistoryPointsById/{id}", method = RequestMethod.DELETE,produces = "application/json")
    public ResponseEntity<String> deleteHistoryById(@PathVariable int id) {
        historyPointService.deleteHistoryPointById(id);
        return ResponseEntity.ok("History deleted successfully");
    }
    @RequestMapping(value = "/insertNewHistoryPoints", method = RequestMethod.POST,produces = "application/json")
    public ResponseEntity<Integer> insertHistory(@RequestBody historyPoint history) {
        int affectedRows = historyPointService.insertHistoryPoint(history);
        if (affectedRows > 0) {
            return ResponseEntity.ok(affectedRows); // 返回受影响的行数
        } else {
            return ResponseEntity.status(HttpStatus.INTERNAL_SERVER_ERROR).body(0); // 插入失败，返回错误状态和0
        }
    }
    @RequestMapping(value = "/updateHistoryPoints", method = RequestMethod.PUT,produces = "application/json")
    public ResponseEntity<Integer> updateHistory(@RequestBody historyPoint history) {
        int affectedRows =historyPointService.updateHistoryPoint(history);
        if (affectedRows > 0) {
            return ResponseEntity.ok(affectedRows); // 返回受影响的行数
        } else {
            return ResponseEntity.status(HttpStatus.INTERNAL_SERVER_ERROR).body(0); // 更新失败，返回错误状态和0
        }
    }

}
