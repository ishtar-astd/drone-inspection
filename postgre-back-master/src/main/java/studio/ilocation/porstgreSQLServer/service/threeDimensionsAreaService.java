package studio.ilocation.porstgreSQLServer.service;

import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;

import studio.ilocation.porstgreSQLServer.dao.threeDimensionsAreaDao;
import studio.ilocation.porstgreSQLServer.entities.TDArea;

@Service
public class threeDimensionsAreaService {
    @Autowired
    private threeDimensionsAreaDao threeDimensionsAreaDao;

    public String getThreeDimensionsAreaList() {
        return threeDimensionsAreaDao.getThreeDimensionsAreaList();
    }

    public String getThreeDimensionsAreaById(int id) {
        return threeDimensionsAreaDao.getThreeDimensionsAreaById(id);
    }

    public String getTdIntersectArray() {
        return threeDimensionsAreaDao.getTdIntersectArray();
    }

    public String getTdIntersectArrayById() {
        return threeDimensionsAreaDao.getTdIntersectArrayById();
    }

    public void deleteTdAreaById(int id) {
        threeDimensionsAreaDao.deleteTdAreaById(id);
    }

    public int insertTdArea(TDArea data) {
        return threeDimensionsAreaDao.insertTdArea(data);
    }
}
