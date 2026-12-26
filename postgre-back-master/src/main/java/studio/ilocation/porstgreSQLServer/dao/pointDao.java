package studio.ilocation.porstgreSQLServer.dao;

import java.util.List;
import org.apache.ibatis.annotations.Mapper;

import studio.ilocation.porstgreSQLServer.entities.PointUpdateRequest;
import studio.ilocation.porstgreSQLServer.entities.point;
@Mapper
public interface pointDao {
// ————————————————————————航线————————————————————————

    // 声明全部航点航线获取接口
    String getPointList();

    String getPointById(int id);

    void deletePointById(int id);

    int insertPoint(point point);

    int updatePoint(point point);

    // 只更新航点航线的坐标
    int updatePointCoordinate(PointUpdateRequest request);

    // 根据航点坐标删除航点
    void deletePointByPoint(String point);
}

