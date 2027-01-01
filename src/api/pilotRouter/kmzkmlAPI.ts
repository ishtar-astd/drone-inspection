import http from "./axios";
const workspace_id = "e3dea0f5-37f2-4d79-ae58-490af3228069" as string;
// 从kmz文件中获取kml文件
export function getKmlFromKmz(data: any) {
  return http({
    url: `/workspaces/${workspace_id}/waylines/kmzKml`,
    // headers: {
		// 	'x-auth-token': (localStorage.getItem('x-auth-token') || ''),
		// },
    method: "post",
    data,
  });
}
// 从kml文件中获取坐标
export function getPointListFromKml(data: any) {
  return http({
    url: `/workspaces/${workspace_id}/waylines/pointList`,
    // headers: {
		// 	'x-auth-token': (localStorage.getItem('x-auth-token') || ''),
		// },
    method: "post",
    data,
  });
}