const pi = 3.1415926535897932384626;
const a = 6378245.0;// 椭球长半轴
const ee = 0.00669342162296594323;// 椭球偏心率平方

import transform from "./transForm";

// 简单方法，可用二分查找等方法提高精度
export default function gcj02ToWgs84(lat, lon){
   const coord = transform(lat,lon);
   const lontitude = lon * 2 - coord[0]
   const latitude = lat * 2 -coord[1]
    return [latitude,lontitude]
}