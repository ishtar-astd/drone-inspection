import request from "@/api/http/request";

// 获取kml文件
export async function postKml(data: any) {
    const resp = await request.post('/autoKml', data)
    return resp.data
}
// 获取wpml文件
export async function postWpml(data: any) {
    const resp = await request.post('/autoWpml', data)
    return resp.data
}