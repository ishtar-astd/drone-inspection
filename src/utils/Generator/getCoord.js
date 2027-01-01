import axios from 'axios';

const USER_ID_WEB = 'a1559e7c-8dd8-4780-b952-100cc4797da2'
const USER_ID_PILOT = 'be7c6c3d-afe9-4be4-b9eb-c55066c0914e'
const WORKSPACES_ID = 'e3dea0f5-37f2-4d79-ae58-490af3228069'

const GetCoordFromKML = `http://127.0.0.1:6789/workspaces/${WORKSPACES_ID}/waylines/singlePoint`

export const getCoord = async() => {
await axios.get(GetCoordFromKML,{
    headers: {
            'x-auth-token': (localStorage.getItem('x-auth-token') || '')
        },
})
    .then(function (response) {
    // 请求成功，处理响应数据
    console.log(response.data);
    })
    .catch(function (error) {
    // 请求失败，处理错误情况
    console.error('Error during kmz to kml conversion:', error);
    })
    .finally(function () {
    // 请求完成后的回调（无论成功或失败）
    });}