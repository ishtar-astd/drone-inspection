import http from "./axios";

// 获取全部航区信息
export function getAreaList() {
  return http({
    url: "/uavRouter/getArea",
    method: "get",
  });
}
// 根据航区id获取航区信息
export function getAreaById(id: number) {
  return http({
    url:`/uavRouter/getAreaById/${id}`,
    method: "get",
  });
}
// 根据航区信息删除
export function deleteAreaById(id: number) {
  return http({
    url: `/uavRouter/deleteAreaById/${id}`,
    method: "delete",
  });
}
// 添加航区信息
export function insertArea(data: any) {
  return http({
    url: "/uavRouter/insertNewArea",
    method: "post",
    data,
  });
}
// 更新航区航线信息
export function updateArea(data: any) {
  return http({
    url: "/uavRouter/updateArea",
    method: "put",
    data,
    headers: {
      'Content-Type': 'application/json'
    }
  });
}
// 更新航区坐标
export function updateAreaCoordinate(data: any) {
  return http({
    url: "/uavRouter/updateAreaCoordinate",
    method: "put",
    data,
    headers: {
      'Content-Type': 'application/json'
    }
  });
}