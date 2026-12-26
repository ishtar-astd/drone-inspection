package studio.ilocation.porstgreSQLServer.dao;

import org.apache.ibatis.annotations.Mapper;

import studio.ilocation.porstgreSQLServer.entities.TDArea;

@Mapper
public interface threeDimensionsAreaDao {

    String getThreeDimensionsAreaList();

    String getThreeDimensionsAreaById(int id);

    String getTdIntersectArray();

    String getTdIntersectArrayById();

    void deleteTdAreaById(int id);

    int insertTdArea(TDArea data);
}