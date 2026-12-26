import http from "./axios";

// 获取全部航点信息
export function getPointList() {
  return http({
    url: "/uavRouter/getPointModel",
    method: "get",
  });
}

// 按照id获取航点信息
export function getPointById(id: number) {
  return http({
    url: `/uavRouter/getPointById/${id}`,
    method: "get",
  });
}
// 添加航点信息
export function insertPoint(data: any) {
  return http({
    url: "/uavRouter/insertPoint",
    method: "post",
    data,
  });
}

// 删除航点信息
export function deletePointById(id: number) {
  return http({
    url: `/uavRouter/deletePointById/${id}`,
    method: "delete",
    params: { id },
  });
}

// 更新航点信息
export function updatePoint(data: any) {
  return http({
    url: "/uavRouter/updatePoint",
    method: "put",
    data,
  });
}
// 更新航点坐标
export function updatePointCoordinate(data: any) {
  return http({
    url: "/uavRouter/updateOnlyPoint",
    method: "put",
    data,
    headers: {
      'Content-Type': 'application/json'
    }
  });
}

// 匹配航点坐标删除航点
export function deletePointByCoordinate(point: string) {
  return http({
    url: `/uavRouter/deleteByCoord/${point}`,
    method: "delete",
    params:{point}
  });
}