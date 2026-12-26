import os
import cv2
import numpy as np
import pandas as pd
# from osgeo import gdal, osr  # GDAL not available
from pyproj import CRS, Transformer
import time
import json


# 配置路径与参数
ORTHO_PATH = r"E:\tcy_data\FullStack\Django\DJI_yolo\app01\datas\kongzhidian5_transparent_mosaic_group1.tif"
OUTPUT_TILES_DIR = r"E:\jiayou\fenkuaitest"
TILES_FEATURES_DIR = r"E:\tcy_data\FullStack\Django\DJI_yolo\app01\datas\50"
FEATURES_SUBDIR = r"E:\tcy_data\FullStack\Django\DJI_yolo\app01\datas\50"  # 生成 .npz 的目录
# 分块参数必须与生成 .npz 时一致
TILE_SIZE_M = 50.0
OVERLAP_M = 5.0

# 时间戳转秒数
def parse_timestamp(ts_str):
    parts = ts_str.strip().split('-->')[0].strip().split(':')
    if len(parts) == 2:
        minutes, sec = map(float, parts)
        return int(minutes) * 60 + sec
    elif len(parts) == 3:
        hours, minutes, sec = map(float, parts)
        return int(hours) * 3600 + int(minutes) * 60 + sec
    raise ValueError(f"无法解析: {ts_str}")

# 图像坐标转地理坐标
def img_to_geo(img_points, H):
    # 格式[(x1, y1), (x2, y2), ...]
    # 将H转换为numpy矩阵（方便矩阵运算）
    H_mat = np.array(H, dtype=np.float64)
    geo_points = []

    for (x, y) in img_points:
        # 1. 构建图像坐标的齐次形式 (x, y, 1)
        img_homogeneous = np.array([x, y, 1], dtype=np.float64).reshape(3, 1)

        # 2. 应用单应性矩阵H进行转换
        geo_homogeneous = H_mat @ img_homogeneous  # 矩阵乘法

        # 3. 归一化（除以第三个分量w）
        w = geo_homogeneous[2, 0]
        if abs(w) < 1e-8:  # 避免除以0（理论上不会发生，H是可逆矩阵）
            raise ValueError("单应性矩阵转换异常，w接近0")

        X = geo_homogeneous[0, 0] / w  # 地理X坐标
        Y = geo_homogeneous[1, 0] / w  # 地理Y坐标

        geo_points.append((X, Y))

    return geo_points

def change_Coordinate(x0, y0):
    # 创建转换器：WGS84 (EPSG:4326) → CGCS2000 / 3-degree Gauss-Kruger CM 117E (EPSG:4548)
    transformer = Transformer.from_crs("EPSG:4326", "EPSG:4548", always_xy=True)

    x, y = transformer.transform(x0, y0)

    print(f"原始经纬度: {x0:.6f}°E, {y0:.6f}°N")
    print(f"投影坐标: X={x:.2f} m, Y={y:.2f} m")
    return x, y

def reverse_coordinate(x, y):
    """
    将投影坐标 (CGCS2000 / 3-degree Gauss-Kruger CM 117E, EPSG:4548)
    转换为地理坐标 (WGS84 经纬度, EPSG:4326)

    参数:
        x (float): 投影坐标 X（东坐标，单位：米）
        y (float): 投影坐标 Y（北坐标，单位：米）

    返回:
        tuple: (经度, 纬度) 单位：度
    """
    # 创建反向转换器：EPSG:4548 → EPSG:4326
    transformer = Transformer.from_crs("EPSG:4548", "EPSG:4326", always_xy=True)

    lon, lat = transformer.transform(x, y)

    print(f"投影坐标: X={x:.2f} m, Y={y:.2f} m")
    print(f"转换为经纬度: {lon:.6f}°E, {lat:.6f}°N")

    return lon, lat

# 获取影像地理信息
def get_geo_info(dataset):
    wkt = dataset.GetProjection()
    srs = osr.SpatialReference()
    srs.ImportFromWkt(wkt)
    transform = dataset.GetGeoTransform()
    pixel_size = abs(transform[1])
    return srs, transform, pixel_size

# 计算图块行列号
def xy_to_tile_index(x, y, x0, y0, step_m, ncols, nrows):
    col = int((x - x0) // step_m)
    row = int((y0 - y) // step_m)
    col = max(0, min(col, ncols - 1))
    row = max(0, min(row, nrows - 1))
    return row, col

def get_3x3_neighbor_ids(center_row, center_col, nrows, ncols):
    #获取3*3邻域图块ID
    tile_ids = []
    for dr in [-1, 0, 1]:
        for dc in [-1, 0, 1]:
            r, c = center_row + dr, center_col + dc
            if 0 <= r < nrows and 0 <= c < ncols:
                tile_ids.append(r * ncols + c)
    return sorted(tile_ids)


# SIFT + RANSAC
def create_sift_detector():
    #创建SIFT检测器参数与生成.npz时一致
    return cv2.SIFT_create(
        nfeatures=1000,
        nOctaveLayers=3,
        contrastThreshold=0.04,
        edgeThreshold=10,
        sigma=1.6
    )
# 图像预处理 + SIFT 检测器
def preprocess_image(img):
    #标准化预处理：转灰度到归一化到均衡化
    if len(img.shape) == 3:
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    else:
        gray = img.copy()

    # 归一化到 0-255 并转为 uint8与生成 .npz 时一致
    gray = cv2.normalize(gray, None, 0, 255, cv2.NORM_MINMAX).astype(np.uint8)
    gray = cv2.equalizeHist(gray)  # 增强对比度
    return gray
def match_frame_to_tiles(video_frame, tile_ids, tiles_dir):
    sift = create_sift_detector()
    frame_gray = preprocess_image(video_frame)
    kp1, des1 = sift.detectAndCompute(frame_gray, None)

    if des1 is None or len(des1) == 0:
        print(f" 当前视频帧未检测到任何描述！")
        return -1, None, float('inf'), 0

    print(f" 视频帧检测到 {len(kp1)} 个 SIFT 关键点")

    best_tile_id = -1
    best_H = None
    min_error = float('inf')
    max_inliers = 0

    for tile_id in tile_ids:
        npz_path = os.path.join(tiles_dir, FEATURES_SUBDIR, f"tile_{tile_id:04d}.npz")
        if not os.path.exists(npz_path):
            print(f" 图块 {tile_id} 的特征文件不存在: {npz_path}")
            continue

        try:
            data = np.load(npz_path)
            kp_pts = data['keypoints']           # shape=(N, 2)
            des2 = data['descriptors'].astype(np.float32)  # 确保 float32

            if len(kp_pts) == 0 or des2.size == 0:
                print(f" 图块 {tile_id} 特征为空！")
                continue

            print(f" 加载图块 {tile_id}，关键点数: {len(kp_pts)}，描述子形状: {des2.shape}")

            # SIFT 匹配：BFMatcher + Lowe's Ratio Test
            bf = cv2.BFMatcher(cv2.NORM_L2, crossCheck=False)
            matches = bf.knnMatch(des1, des2, k=2)

            if len(matches) < 2:
                print(f" 图块 {tile_id}: 匹配对太少")
                continue

            good_matches = []
            for m, n in matches:
                if m.distance < 0.75 * n.distance:
                    good_matches.append(m)

            if len(good_matches) < 10:
                print(f" 图块 {tile_id}: 匹配数不足 ({len(good_matches)})")
                continue

            print(f"图块 {tile_id}: 找到 {len(good_matches)} 个高质量匹配")

            # 计算 Homography
            src_pts = np.float32([kp1[m.queryIdx].pt for m in good_matches]).reshape(-1, 1, 2)
            dst_pts = np.float32([kp_pts[m.trainIdx] for m in good_matches]).reshape(-1, 1, 2)

            H, mask = cv2.findHomography(src_pts, dst_pts, cv2.RANSAC, 5.0)
            if H is None:
                print(f"图块 {tile_id}: findHomography 返回 None")
                continue

            inliers_mask = mask.ravel().astype(bool)
            inliers_count = np.sum(mask)
            print(f"图块 {tile_id}: 内点数 = {inliers_count}")

            if inliers_count >= 4:
                # 使用内点重新拟合
                src_inliers = src_pts[inliers_mask]
                dst_inliers = dst_pts[inliers_mask]
                H_refined, _ = cv2.findHomography(src_inliers, dst_inliers, method=0)  # 最小二乘
                proj_pts = cv2.perspectiveTransform(src_inliers, H_refined)
                reprojection_error = np.mean(np.linalg.norm(dst_inliers - proj_pts, axis=2))

                print(f" 图块 {tile_id}: 重投影误差 = {reprojection_error:.3f}px")

                if inliers_count > max_inliers or (inliers_count == max_inliers and reprojection_error < min_error):
                    best_tile_id = tile_id
                    best_H = H_refined
                    min_error = reprojection_error
                    max_inliers = inliers_count
            else:
                print(f" 图块 {tile_id}: 内点不足 {inliers_count}")

        except Exception as e:
            print(f" 图块 {tile_id} 处理异常: {e}")
            import traceback
            traceback.print_exc()
            continue

    if best_tile_id == -1:
        print("所有候选图块均匹配失败")
    else:
        print(f" 最佳匹配图块: {best_tile_id}, 内点={max_inliers}, 误差={min_error:.3f}px")

    return best_tile_id, best_H, min_error, max_inliers

def main_f(dic, frame, target_li, fen_dict):
    # 打开影像
    # dataset = gdal.Open(ORTHO_PATH)
    # if not dataset:
    #     raise FileNotFoundError(f"无法打开正射影像: {ORTHO_PATH}")
    #
    # # 👇 新增这几行来打印投影信息
    # projection_wkt = dataset.GetProjection()  # 获取 WKT 格式的投影信息
    # geotransform = dataset.GetGeoTransform()  # 获取地理变换参数
    #
    # print("投影信息 (WKT):")
    # print(projection_wkt)
    #
    # # 解析为更易读的格式
    # srs = osr.SpatialReference()
    # srs.ImportFromWkt(projection_wkt)
    #
    # print("\n坐标系详细信息:")
    # print(f"  投影名称: {srs.GetAttrValue('projcs') or '地理坐标系 (无投影)'}")
    # print(f"  大地基准: {srs.GetAttrValue('datum')}")
    # print(f"  单位: {srs.GetAttrValue('unit')}")
    # print(f"  EPSG 代码: {srs.GetAuthorityCode(None)}")  # 如 4326, 32650, 4547 等
    #
    # print(f"\n地理变换 GeoTransform: {geotransform}")
    # print(f"左上角坐标 (X0, Y0): {geotransform[0]:.2f}, {geotransform[3]:.2f}")
    # 前提配置
    gdal.UseExceptions()
    dataset = gdal.Open(ORTHO_PATH)
    # print("datasets:",dataset.dst_srs.ExportToWkt())
    if not dataset:
        raise FileNotFoundError(f"无法打开正射影像: {ORTHO_PATH}")

    width = dataset.RasterXSize
    height = dataset.RasterYSize
    srs, geo_transform, pixel_size_m = get_geo_info(dataset)

    x0, y0 = geo_transform[0], geo_transform[3]

    print(f"x0:{x0}, y0:{y0}")
    step_m = TILE_SIZE_M - OVERLAP_M
    step_px = int(step_m / pixel_size_m)
    ncols = (width + step_px - 1) // step_px
    nrows = (height + step_px - 1) // step_px

    print(f"正射影像: {width}x{height}, 分块: {nrows}×{ncols} ({TILE_SIZE_M}m, 步长{step_m:.1f}m)")

    # 坐标转换器 WGS84 -> 正射影像投影
    dst_wkt = dataset.GetProjection()
    dst_srs = osr.SpatialReference()
    dst_srs.ImportFromWkt(dst_wkt)
    # transformer = Transformer.from_crs("EPSG:4326", dst_srs.ExportToWkt(), always_xy=True
    print("dst_srs:",dst_srs.ExportToWkt())
    # 明确指定目标 CRS 为 EPSG:4548
    source_crs = CRS.from_epsg(4326)  # WGS84 经纬度
    target_crs = CRS.from_epsg(4548)  # CGCS2000 / 3-degree Gauss-Kruger CM 117E

    transformer = Transformer.from_crs(source_crs, target_crs, always_xy=True)

    # 输入开始时间，输出总秒数
    # timestamp_sec = parse_timestamp(dic["timestamp"])

    # 处理开始时间
    start_time = time.time()

    # 将 GPS 坐标转为投影坐标 → 定位所在图块
    # try:
    lat, lon = dic['latitude'], dic['longitude']
    # lat, lon = change_Coordinate(lat, lon)
    # center_x, center_y = transformer.transform(lat, lon)
    center_x, center_y = transformer.transform(lon, lat)
    print(f"center_x:{center_x}, center_y:{center_y}")

    yaw = dic['gb_yaw']

    center_row, center_col = xy_to_tile_index(center_x, center_y, x0, y0, step_m, ncols, nrows)
    tile_ids = get_3x3_neighbor_ids(center_row, center_col, nrows, ncols)

    # 执行 SIFT 配准
    best_tile_id, H, avg_error_pixel, inliers_count = match_frame_to_tiles(frame, tile_ids, OUTPUT_TILES_DIR)

    avg_error_meter = avg_error_pixel * pixel_size_m if avg_error_pixel != float('inf') else None
    processing_time = time.time() - start_time

    dic = {
        # 'video_time_sec': round(video_time_sec, 3),
        'latitude': lat,
        'longitude': lon,
        'yaw': yaw,
        'center_tile_row': center_row,
        'center_tile_col': center_col,
        'candidate_tile_ids': tile_ids,
        'best_tile_id': best_tile_id,
        'homography_matrix': H.tolist() if H is not None else None,
        'avg_reprojection_error_pixel': round(avg_error_pixel, 3) if avg_error_pixel != float('inf') else None,
        'avg_reprojection_error_meter': round(avg_error_meter, 3) if avg_error_meter else None,
        'inliers_count': inliers_count,
        'processing_time_sec': round(processing_time, 3),
    }

    status = f"成功(ID={best_tile_id})" if best_tile_id != -1 else "失败"
    error_str = f"{avg_error_pixel:.2f}px" if avg_error_pixel != float('inf') else "inf"
    print(f"帧: 匹配 {tile_ids}, 最佳: {status}, "
          f"误差={error_str}, 内点={inliers_count}, 耗时={processing_time:.3f}s")

    print(f"转换矩阵：{H}")
    geo_points = img_to_geo(target_li, H)
    print("geo_points:",geo_points)
    # 转换
    tile_x0 = fen_dict["x"]
    tile_y0 = fen_dict["y"]
    print(f"图块左上角地理坐标: X={tile_x0:.2f}, Y={tile_y0:.2f}")
    #
    # 构造GeoTransform
    tile_gt = (tile_x0, pixel_size_m, 0, tile_y0, 0, -pixel_size_m)
    #
    # 转换每个目标点
    for (x_img, y_img) in target_li:
        src_pt = np.array([x_img, y_img, 1])
        dst_homogeneous = H @ src_pt
        w = dst_homogeneous[2]

        if abs(w) < 1e-8:
            raise ValueError("单应性变换 w ≈ 0")

        u = dst_homogeneous[0] / w
        v = dst_homogeneous[1] / w

        # 转换成地理坐标
        X_geo = tile_gt[0] + u * tile_gt[1] + v * tile_gt[2]
        Y_geo = tile_gt[3] + u * tile_gt[4] + v * tile_gt[5]
        X_geo,Y_geo = reverse_coordinate(X_geo, Y_geo)
        geo_points.append((X_geo, Y_geo))
        print(f"({x_img}, {y_img}) -> 图块像素({u:.1f}, {v:.1f}) -> 地理坐标({X_geo:.6f}, {Y_geo:.6f})")

    print("图像坐标 -> 地理坐标：")
    for img, geo in zip(target_li, geo_points):
        print(f"({img[0]}, {img[1]}) -> ({geo[0]:.2f}, {geo[1]:.2f})")

    return geo_points
    # except Exception as e:
    #     print(f"该帧无 GPS 数据 或 坐标转换失败: {e}")
    #     return None

# dic = {
#     # "timestamp": "00:00:00,033",
#     "latitude": 28.716397,
#     "longitude": 115.822704,
#     "gb_yaw":  63.1,
#
# }
# pic = cv2.imread(r"E:\tcy_data\FullStack\Django\DJI_yolo\Algorithm\img_1.png")
# li = [(200, 200)]
# fen_dic = {
#     "x":384912.53,
#     "y": 3178796.52
# }
# result = main_f(dic, pic, li, fen_dic)


