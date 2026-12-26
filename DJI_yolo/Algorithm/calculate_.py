"""
Matrice3TD 镜头垂直于地面朝下，计算出图像中目标（如车辆）中心点的坐标
测试误差范围：
"""
import math

# 广角镜头参数参数：
WIDE_HFOV = 71.1
WIDE_VFOV = 56.4
Horizontal_view = 71.1 # 无人机水平视场角
# 分辨率：8064×6048
WIDE_Resolution_X = 8064   # X 轴栅格数
WIDE_Resolution_Y = 6048   # Y 轴栅格数
R = 6371000  # 地球半径（米）

# 长焦镜头参数
TELEPHOTO_HFOV = 12
TELEPHOTO_VFOV = 9
# 分辨率：4000×3000
TELEPHOTO_Resolution_X = 4000   # X 轴栅格数
TELEPHOTO_Resolution_Y = 3000   # Y 轴栅格数

def calculate_pixel_length(h):
    """
    计算像素长度
    :param h: 无人机相对高度（米）
    :return: 像素长度（米）
    """
    # 计算水平视场角的一半
    half_horizontal_view = Horizontal_view / 2.0

    # 图像长度
    l = 2.0 * h * math.tan(math.radians(half_horizontal_view))

    distance = l / WIDE_Resolution_X
    return distance

def calculate_target_coordinates(x1, y1, x2, y2, heading_angle, longitude, latitude, h):
    """
    计算目标坐标，仅考虑目标位于北半球、东半球
    :param x1: 目标左上角 X 轴像素位置
    :param y1: 目标左上角 Y 轴像素位置
    :param x2: 目标右下角 X 轴像素位置
    :param y2: 目标右下角 Y 轴像素位置
    :param heading_angle: 无人机航向角（度）
    :param longitude: 无人机经度（度）
    :param latitude: 无人机纬度（度）
    :param h: 无人机相对高度（米）
    :return: 目标坐标 (x, y)
    """
    pixel_length = calculate_pixel_length(h)
    # 目标中心点像素坐标
    target_x = (x1 + x2) / 2.0
    target_y = (y1 + y2) / 2.0

    # 无人机像素中心坐标
    drone_x = WIDE_Resolution_X / 2.0
    drone_y = WIDE_Resolution_Y / 2.0

    # 计算相对于中心点的像素位移，yolo 识别输出图像的坐标轴向下为 y 轴增加，需反转，不然后面坐标系无法转换
    raster_dx = target_x - drone_x
    raster_dy = drone_y - target_y

    # 实际距离
    vector_dx = raster_dx * pixel_length
    vector_dy = raster_dy * pixel_length

    # 图像坐标系转为地理坐标系，计算地理坐标系的分量，可理解为将图像坐标系逆时针旋转到与地理坐标系重合
    dx = vector_dx * math.cos(math.radians(-heading_angle)) - vector_dy * math.sin(math.radians(-heading_angle))
    dy = vector_dx * math.sin(math.radians(-heading_angle)) + vector_dy * math.cos(math.radians(-heading_angle))

    # 解算坐标，一纬度约为111km，一经度则还需乘cos(纬度)
    target_lon = longitude + (180 / math.pi) * (dx / (R * math.cos(latitude)))
    target_lat = latitude + (180 / math.pi) * (dy / R)

    # 返回目标坐标
    return target_lon, target_lat

if __name__ == '__main__':
    x, y = calculate_target_coordinates(10, 20, 20, 30, 20, 115.89, 28.68, 5)

    print(f"Target Coordinates: Longitude={x}, Latitude={y}")