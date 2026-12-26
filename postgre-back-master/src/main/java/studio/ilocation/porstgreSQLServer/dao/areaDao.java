package studio.ilocation.porstgreSQLServer.dao;

import org.apache.ibatis.annotations.Mapper;

import studio.ilocation.porstgreSQLServer.entities.areaPoints;
import studio.ilocation.porstgreSQLServer.entities.areaPointsUpdate;

@Mapper
public interface areaDao {
// ————————————————————————区域————————————————————————

    // 声明全部区域获取接口
    String getAreaList();
    
    String getAreaById(int id);
    
    void deleteAreaById(int id);

    // area:"POLYGON((x1 y1, x2 y2, ..., xn yn, x1 y1))"
    int insertArea(areaPoints area);
    
    // 根据区域坐标删除区域
    void deleteAreaByArea(String area);

    // 更新区域
    int updateArea(areaPoints area);

    int updateAreaCoordinate(areaPointsUpdate area);
}
