package studio.ilocation.porstgreSQLServer.service;

import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;

import studio.ilocation.porstgreSQLServer.dao.areaDao;
import studio.ilocation.porstgreSQLServer.entities.areaPoints;
import studio.ilocation.porstgreSQLServer.entities.areaPointsUpdate;

@Service
public class areaService {
    @Autowired
    // 声明区域接口
    private areaDao areaDao;
    // 获取区域数据
    public String getAreaList() {
        return areaDao.getAreaList();
    }
    // 获取单个区域数据
    public String getAreaById(int id) {
        return areaDao.getAreaById(id);
    }
    // 删除区域数据
    public void deleteAreaById(int id) {
        areaDao.deleteAreaById(id);
    }
    // 插入区域数据
    public int insertArea(areaPoints area) {
        return areaDao.insertArea(area);
    }
    // 更新区域数据
    public int updateArea(areaPoints area) {
        return areaDao.updateArea(area);
    }
    // 更新区域坐标
    public int updateAreaCoordinate(areaPointsUpdate area) {
        return areaDao.updateAreaCoordinate(area);
    }
}
