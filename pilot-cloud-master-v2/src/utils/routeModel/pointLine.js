// 创建航点数据模板函数
function createPointDataTemplate(id, point){
    return {
      id,
      index:id-1,
      useGlobalHeight: 1,
      ellipsoidHeight: 111.0,
      height: 231.0,
      useGlobalSpeed: 1,
      waypointSpeed: 3.0,
      useGlobalHeadingParam: 1,
      useGlobalTurnParam: 1,
      useStraightLine: 1,
      gimbalPitchAngle: 5.0,
      isRisky: 1,
      point
    };
  };

  // 用于修改所有数据
 function updatePointData(id,useGlobalHeight, ellipsoidHeight, height, useGlobalSpeed, waypointSpeed, useGlobalHeadingParam, useGlobalTurnParam, useStraightLine, gimbalPitchAngle, isRisky, point){
    return {
      id,
      index:id-1,
      useGlobalHeight,
      ellipsoidHeight,
      height,
      useGlobalSpeed,
      waypointSpeed,
      useGlobalHeadingParam,
      useGlobalTurnParam,
      useStraightLine,
      gimbalPitchAngle,
      isRisky,
      point //eg:"POINT(115.8 28.72)"
    };
  };

// 仅修改航点坐标数据
function updateCoordData(index, point){
  return {
    id:index+1,
    index,
    point
  };
};
  export{
    createPointDataTemplate,
    updatePointData,
    updateCoordData
  }

