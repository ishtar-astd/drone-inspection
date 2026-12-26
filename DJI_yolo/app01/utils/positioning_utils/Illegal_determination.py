import math
from typing import List, Tuple
from pyproj import Transformer
import json
import os
from typing import List, Tuple

# 定义危险区域文件路径
DANGER_AREAS_FILE = os.environ.get(
    'DANGER_AREAS_FILE', os.path.abspath(os.path.join(os.path.join(os.path.dirname(__file__), '..', '..'), 'datas', 'danger_areas.json'))
)

# 缓存变量，避免重复读取文件
_cached_danger_zones = None
_last_modified_time = None

# --------------------------
# 1. 坐标转换与判定工具函数
# --------------------------
def convert_cgcs2000_to_wgs84(x: float, y: float) -> dict:
    """将 CGCS2000 (EPSG:4547) 转为 WGS84 (EPSG:4326)"""
    try:
        transformer = Transformer.from_crs("EPSG:4547", "EPSG:4326", always_xy=True)
        lon, lat = transformer.transform(x, y)
        return {"lon": round(lon, 6), "lat": round(lat, 6)}
    except Exception as e:
        raise ValueError(f"CGCS2000转WGS84失败：{str(e)}")


def out_of_china(lon: float, lat: float) -> bool:
    """判断是否在中国范围内"""
    return not (73.66 <= lon <= 135.05 and 18.16 <= lat <= 53.55)


def wgs84_to_gcj02(wgs_lon: float, wgs_lat: float) -> dict:
    """WGS84 转 GCJ-02（火星坐标系）"""
    if out_of_china(wgs_lon, wgs_lat):
        return {"lon": round(wgs_lon, 6), "lat": round(wgs_lat, 6)}

    PI = math.pi
    a = 6378245.0
    ee = 0.00669342162296594323

    def transform_lat(x, y):
        ret = -100.0 + 2.0 * x + 3.0 * y + 0.2 * y * y + 0.1 * x * y + 0.2 * math.sqrt(abs(x))
        ret += (20.0 * math.sin(6.0 * x * PI) + 20.0 * math.sin(2.0 * x * PI)) * 2.0 / 3.0
        ret += (20.0 * math.sin(y * PI) + 40.0 * math.sin(y / 3.0 * PI)) * 2.0 / 3.0
        ret += (160.0 * math.sin(y / 12.0 * PI) + 320 * math.sin(y * PI / 30.0)) * 2.0 / 3.0
        return ret

    def transform_lon(x, y):
        ret = 300.0 + x + 2.0 * y + 0.1 * x * x + 0.1 * x * y + 0.1 * math.sqrt(abs(x))
        ret += (20.0 * math.sin(6.0 * x * PI) + 20.0 * math.sin(2.0 * x * PI)) * 2.0 / 3.0
        ret += (20.0 * math.sin(x * PI) + 40.0 * math.sin(x / 3.0 * PI)) * 2.0 / 3.0
        ret += (150.0 * math.sin(x / 12.0 * PI) + 300.0 * math.sin(x / 30.0 * PI)) * 2.0 / 3.0
        return ret

    dLat = transform_lat(wgs_lon - 105.0, wgs_lat - 35.0)
    dLon = transform_lon(wgs_lon - 105.0, wgs_lat - 35.0)
    rad_lat = wgs_lat / 180.0 * PI
    magic = math.sin(rad_lat)
    magic = 1 - ee * magic * magic
    sqrt_magic = math.sqrt(magic)
    dLat = (dLat * 180.0) / ((a * (1 - ee)) / (magic * sqrt_magic) * PI)
    dLon = (dLon * 180.0) / (a / sqrt_magic * math.cos(rad_lat) * PI)
    return {
        "lon": round(wgs_lon + dLon, 6),
        "lat": round(wgs_lat + dLat, 6)
    }


def point_in_polygon(point: Tuple[float, float], polygon: List[Tuple[float, float]]) -> bool:
    """判断点是否在多边形内（支持闭合/非闭合多边形）"""
    x, y = point
    n = len(polygon)
    if n < 3:
        return False
    inside = False
    for i in range(n):
        j = (i + 1) % n
        xi, yi = polygon[i]
        xj, yj = polygon[j]
        # 点与顶点重合
        if abs(xi - x) < 1e-8 and abs(yi - y) < 1e-8:
            return True
        # 射线交叉判断
        if (yi > y) != (yj > y):
            x_intersect = ((y - yi) * (xj - xi)) / (yj - yi + 1e-10) + xi
            if x <= x_intersect + 1e-8:
                inside = not inside
    return inside


# --------------------------
# 2. 定义危险区域（可由前端传入或配置）
# --------------------------
# DANGER_ZONES = [
#     # 区域 0
#     [
#         (115.826084, 28.719305),
#         (115.825983, 28.718721),
#         (115.82657, 28.718475),
#         (115.826695, 28.718711),
#         (115.826827, 28.71917),
#         (115.826472, 28.719273)
#     ],
#     # 区域 1
#     [
#         (115.83, 28.72),
#         (115.831, 28.719),
#         (115.832, 28.72),
#         (115.831, 28.721),
#         (115.83, 28.721)
#     ]
# ]


def load_danger_zones_from_file() -> List[List[Tuple[float, float]]]:
    """
    从本地 JSON 文件加载危险区域数据。
    返回格式: List[List[Tuple[lon, lat]]]
    """
    global _cached_danger_zones, _last_modified_time

    # 检查文件是否存在
    if not os.path.exists(DANGER_AREAS_FILE):
        print(f"[警告] 危险区域文件不存在: {DANGER_AREAS_FILE}，使用空区域")
        return []

    try:
        # 获取文件最后修改时间，实现简单缓存
        current_mtime = os.path.getmtime(DANGER_AREAS_FILE)
        if _cached_danger_zones is not None and _last_modified_time == current_mtime:
            return _cached_danger_zones  # 未变化，返回缓存

        with open(DANGER_AREAS_FILE, 'r', encoding='utf-8') as f:
            data = json.load(f)

        # 解析数据：假设结构是 [{"path": [[lon, lat], ...]}, ...]
        danger_zones = []
        for area in data:
            if isinstance(area, dict) and 'path' in area:
                polygon = [(float(p[0]), float(p[1])) for p in area['path'] if len(p) == 2]
                if len(polygon) >= 3:  # 至少3个点才能构成多边形
                    danger_zones.append(polygon)
            else:
                print(f"[警告] 无效的危险区域数据: {area}")

        # 更新缓存
        _cached_danger_zones = danger_zones
        _last_modified_time = current_mtime

        print(f"成功加载 {len(danger_zones)} 个危险区域")
        return danger_zones

    except Exception as e:
        print(f"[错误] 加载危险区域文件失败: {e}")
        return _cached_danger_zones or []  # 失败时返回缓存或空列表
# --------------------------
# 3. 主函数：判断某点是否在危险区域
# --------------------------
def is_point_in_danger_zone_lonlat(lon: float, lat: float, danger_zones: List[List[Tuple[float, float]]] = None) -> bool:
    """
    判断一个 GCJ-02 经纬度点是否处于任意一个危险区域内。
    前提：所有坐标（包括输入点和危险区域）均为 GCJ-02 坐标系，且位于中国境内。
    """
    try:
        # 如果未传入 danger_zones，则从文件加载
        if danger_zones is None:
            danger_zones = load_danger_zones_from_file()

        if not danger_zones:
            return False  # 没有危险区域，安全

        target_point = (lon, lat)  # 已是 GCJ-02，无需转换

        # 判断点是否在任一多边形内
        for zone in danger_zones:
            if point_in_polygon(target_point, zone):
                return True  # 只要在一个区域内就返回 True

        return False  # 所有区域都不包含该点

    except Exception as e:
        print(f"[错误] 坐标处理失败 ({lon}, {lat}): {e}")
        return False

def change_Coordinate(x0, y0):
    # 创建转换器：WGS84 (EPSG:4326) → CGCS2000 / 3-degree Gauss-Kruger CM 117E (EPSG:4548)
    transformer = Transformer.from_crs("EPSG:4326", "EPSG:4548", always_xy=True)

    x, y = transformer.transform(x0, y0)

    print(f"原始经纬度: {x0:.6f}°E, {y0:.6f}°N")
    print(f"投影坐标: X={x:.2f} m, Y={y:.2f} m")
    return x, y
y, x = change_Coordinate(115.8259,28.7191)
status = is_point_in_danger_zone_lonlat(115.8259, 28.7191)
print(status)