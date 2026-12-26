package studio.ilocation.porstgreSQLServer.service;

import java.util.List;

import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;

import studio.ilocation.porstgreSQLServer.dao.historyPointDao;
import studio.ilocation.porstgreSQLServer.entities.historyPoint;

@Service
public class historyPointService {
    @Autowired
    private historyPointDao historyPointDao;
    
    public List<historyPoint> getHistoryPointList() {
        return  historyPointDao.getHistoryPointList();
    }

    public historyPoint getHistoryPointById(int id) {
        return  historyPointDao.getHistoryPointById(id);
    }

    public void deleteHistoryPointById(int id) {
        historyPointDao.deleteHistoryPointById(id);
    }

    public int insertHistoryPoint(historyPoint router) {
        return historyPointDao.insertHistoryPoint(router);
    }

    public int updateHistoryPoint(historyPoint router) {
        return historyPointDao.updateHistoryPoint(router);
    }
}
