package studio.ilocation.porstgreSQLServer.service;

import java.util.List;

import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;

import studio.ilocation.porstgreSQLServer.dao.pointDao;
import studio.ilocation.porstgreSQLServer.entities.PointUpdateRequest;
import studio.ilocation.porstgreSQLServer.entities.point;


@Service
public class pointService {
    @Autowired
    // 声明航点航线接口
    private pointDao pointDao;

    // 获取航点航线数据
    public String queryPoints() {
        return pointDao.getPointList();
    }

    // 获取单个航点航线数据
    public String queryPointById(int id) {
        return pointDao.getPointById(id);
    }

    // 删除航点航线数据
    public void deletePointById(int id) {
        pointDao.deletePointById(id);
    }

    // 插入航点航线数据
    public int insertPoint(point point) {
       return pointDao.insertPoint(point);
    }

    // 更新航点航线数据
    public int updatePoint(point point) {
        return pointDao.updatePoint(point);
     }
    // public point updatePoint(int id,point point) {
    //    return pointDao.updatePoint(id,point);
    // }

    // 只更新航点航线的坐标
    public int updatePointCoordinate(PointUpdateRequest request) {
        return pointDao.updatePointCoordinate(request);
    }

    // 根据航点坐标删除航点
    public void deletePointByPoint(String point) {
        pointDao.deletePointByPoint(point);
    }
}
