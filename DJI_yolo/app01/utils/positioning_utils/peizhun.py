import os
import cv2
import numpy as np
import pandas as pd
from osgeo import gdal, osr
from pyproj import Transformer
import time
import json

# 配置路径与参数
ORTHO_PATH = r"C:\Users\ch011\Desktop\无人机目标定位算法\kongzhidian5_transparent_mosaic_group1.tif"
GPS_CSV_PATH = r"C:\Users\ch011\Desktop\无人机目标定位算法\DJI_20251003164235_0001_V_metadata_with_xy.csv"
VIDEO_PATH = r"C:\Users\ch011\Desktop\无人机目标定位算法\78562a083aa41ce29ae8a17a753d2a34_raw.mp4"
OUTPUT_TILES_DIR = r"E:\jiayou\fenkuaitest"
FEATURES_SUBDIR = r"C:\Users\ch011\Desktop\无人机目标定位算法\50"  # 生成 .npz 的目录
TILES_FEATURES_DIR = r"C:\Users\ch011\Desktop\无人机目标定位算法\50"

# 分块参数必须与生成 .npz 时一致
TILE_SIZE_M = 50.0
OVERLAP_M = 5.0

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

def create_sift_detector():
    #创建SIFT检测器参数与生成.npz时一致
    return cv2.SIFT_create(
        nfeatures=1000,
        nOctaveLayers=3,
        contrastThreshold=0.04,
        edgeThreshold=10,
        sigma=1.6
    )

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

def tile_index_to_id(row, col, ncols):
    return row * ncols + col

def get_3x3_neighbor_ids(center_row, center_col, nrows, ncols):
    #获取3*3邻域图块ID
    tile_ids = []
    for dr in [-1, 0, 1]:
        for dc in [-1, 0, 1]:
            r, c = center_row + dr, center_col + dc
            if 0 <= r < nrows and 0 <= c < ncols:
                tile_ids.append(r * ncols + c)
    return sorted(tile_ids)

# 时间解析与最近 GPS 查找
def parse_timestamp(ts_str):
    parts = ts_str.strip().split(':')
    if len(parts) == 2:
        minutes, sec = map(float, parts)
        return int(minutes) * 60 + sec
    elif len(parts) == 3:
        hours, minutes, sec = map(float, parts)
        return int(hours) * 3600 + int(minutes) * 60 + sec
    raise ValueError(f"无法解析: {ts_str}")

def find_closest_gps_row(gps_df, target_time):
    idx = (gps_df['timestamp_sec'] - target_time).abs().idxmin()
    return gps_df.iloc[idx]

# SIFT + RANSAC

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

# 主函数
def main():
    gdal.UseExceptions()
    dataset = gdal.Open(ORTHO_PATH)
    # if not dataset:
    #     raise FileNotFoundError(f"无法打开正射影像: {ORTHO_PATH}")
    #
    # width = dataset.RasterXSize
    # height = dataset.RasterYSize
    # srs, geo_transform, pixel_size_m = get_geo_info(dataset)
    #
    # x0, y0 = geo_transform[0], geo_transform[3]
    # step_m = TILE_SIZE_M - OVERLAP_M
    # step_px = int(step_m / pixel_size_m)
    # ncols = (width + step_px - 1) // step_px
    # nrows = (height + step_px - 1) // step_px
    #
    # print(f"正射影像: {width}x{height}, 分块: {nrows}×{ncols} ({TILE_SIZE_M}m, 步长{step_m:.1f}m)")

    # 坐标转换器 WGS84 -> 正射影像投影
    dst_wkt = dataset.GetProjection()
    dst_srs = osr.SpatialReference()
    dst_srs.ImportFromWkt(dst_wkt)
    transformer = Transformer.from_crs("EPSG:4326", dst_srs.ExportToWkt(), always_xy=True)

    # 加载 GPS 数据
    gps_df = pd.read_csv(GPS_CSV_PATH)
    gps_df['timestamp_sec'] = gps_df['timestamp'].apply(parse_timestamp)
    print(f"加载 {len(gps_df)} 条 GPS 数据")

    # 打开视频
    cap = cv2.VideoCapture(VIDEO_PATH)
    if not cap.isOpened():
        raise IOError(f"无法打开视频: {VIDEO_PATH}")
    fps = cap.get(cv2.CAP_PROP_FPS)
    frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    frame_interval = int(round(fps))  # 每秒一帧

    print(f"视频 FPS={fps:.1f}, 总帧数={frame_count}, 处理间隔={frame_interval}帧")

    matched_results = []

    for frame_idx in range(0, frame_count, frame_interval):
        cap.set(cv2.CAP_PROP_POS_FRAMES, frame_idx)
        ret, frame = cap.read()
        if not ret:
            print("视频读取结束")
            break

        start_time = time.time()
        video_time_sec = frame_idx / fps

        try:
            gps_row = find_closest_gps_row(gps_df, video_time_sec)
            lat, lon, yaw = gps_row['latitude'], gps_row['longitude'], gps_row['gb_yaw']
        except Exception as e:
            print(f"时间 {video_time_sec:.3f}s 附近无 GPS 数据")
            continue

        # 将 GPS 坐标转为投影坐标 → 定位所在图块
        try:
            center_x, center_y = transformer.transform(lon, lat)
        except Exception as e:
            print(f"坐标转换失败: {e}")
            continue

        center_row, center_col = xy_to_tile_index(center_x, center_y, x0, y0, step_m, ncols, nrows)
        tile_ids = get_3x3_neighbor_ids(center_row, center_col, nrows, ncols)

        # 执行 SIFT 配准
        best_tile_id, H, avg_error_pixel, inliers_count = match_frame_to_tiles(frame, tile_ids, OUTPUT_TILES_DIR)

        avg_error_meter = avg_error_pixel * pixel_size_m if avg_error_pixel != float('inf') else None
        processing_time = time.time() - start_time

        matched_results.append({
            'frame_id': frame_idx,
            'video_time_sec': round(video_time_sec, 3),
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
        })

        status = f"成功(ID={best_tile_id})" if best_tile_id != -1 else "失败"
        error_str = f"{avg_error_pixel:.2f}px" if avg_error_pixel != float('inf') else "inf"
        print(f"帧 {frame_idx}: 匹配 {tile_ids}, 最佳: {status}, "
              f"误差={error_str}, 内点={inliers_count}, 耗时={processing_time:.3f}s")

    cap.release()
    cv2.destroyAllWindows()

    # 保存结果
    result_df = pd.DataFrame(matched_results)
    result_csv = os.path.join(OUTPUT_TILES_DIR, "sift_frame_to_tile_mapping.csv")
    result_df.to_csv(result_csv, index=False)
    print(f" 结果已保存至: {result_csv}")

#
# if __name__ == "__main__":
#     main()