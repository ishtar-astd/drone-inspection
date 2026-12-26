package studio.ilocation.porstgreSQLServer.dao;

import java.util.List;

import org.apache.ibatis.annotations.Mapper;

import studio.ilocation.porstgreSQLServer.entities.historyPoint;

@Mapper
public interface historyPointDao {
// ————————————————————————历史点————————————————————————


    List<historyPoint> getHistoryPointList();
    
    historyPoint getHistoryPointById(int id);

    void deleteHistoryPointById(int id);

    int insertHistoryPoint(historyPoint router);

    int updateHistoryPoint(historyPoint router);
}
