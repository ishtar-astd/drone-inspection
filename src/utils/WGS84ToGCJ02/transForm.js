const pi = 3.1415926535897932384626;
const a = 6378245.0;// 椭球长半轴
const ee = 0.00669342162296594323;// 椭球偏心率平方
import transformLat from "./translat";// 使用lat转换方法
import transformLon from "./translon";// 使用lon转换方法
import outOfChina from "./IsInCHINA";// 判断是否在中国
export default function transform(lat, lon){
    if (outOfChina(lat, lon)) {
        return new Gps(lat, lon);
    }
    let dLat = transformLat(lon - 105.0, lat - 35.0);
    let dLon = transformLon(lon - 105.0, lat - 35.0);
    let radLat = lat / 180.0 * pi;
    let magic = Math.sin(radLat);
    magic = 1 - ee * magic * magic;
    let sqrtMagic = Math.sqrt(magic);
    dLat = (dLat * 180.0) / ((a * (1 - ee)) / (magic * sqrtMagic) * pi);
    dLon = (dLon * 180.0) / (a / sqrtMagic * Math.cos(radLat) * pi);
    let mgLat = lat + dLat;
    let mgLon = lon + dLon;
    return [mgLat, mgLon];
}
