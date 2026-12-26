import os
import cv2
import numpy as np
from osgeo import gdal, osr
from pyproj import CRS, Transformer
import time

# ------------------- 核心配置（需根据你的数据修改） -------------------
# 1. 指定的小块正射影像路径
SMALL_ORTHO_PATH = r"E:\tcy_data\FullStack\Django\DJI_yolo\app01\utils\positioning_utils\cropped_tiff_results\ortho_cropped_20251031_200745_362.tif"
# 2. 视频帧/图像路径
VIDEO_FRAME_PATH = r"E:\tcy_data\FullStack\Django\DJI_yolo\Algorithm\img_1.png"
# 3. 目标像素坐标（格式：[(x1,y1), (x2,y2), ...]）
TARGET_PIXEL_LIST = [(200, 200)]
# 4. 坐标系统参数（CGCS2000高斯克吕格117E）
TARGET_EPSG = 4548  # 小块正射影像的投影坐标系EPSG
SOURCE_EPSG = 4326  # 原始GPS经纬度坐标系（WGS84）


# ------------------- 工具函数 -------------------
def get_small_ortho_geo_info(small_ortho_path):
    """获取指定小块正射影像的地理信息（投影、像素大小、左上角坐标）"""
    gdal.UseExceptions()
    dataset = gdal.Open(small_ortho_path)
    if not dataset:
        raise FileNotFoundError(f"无法打开指定小块正射影像: {small_ortho_path}")

    # 1. 投影信息
    proj_wkt = dataset.GetProjection()
    srs = osr.SpatialReference()
    srs.ImportFromWkt(proj_wkt)

    # 2. 地理变换参数（左上角坐标、像素大小）
    geo_transform = dataset.GetGeoTransform()
    # geo_transform格式：(X0, 像素宽度, 0, Y0, 0, -像素高度)
    x0 = geo_transform[0]  # 小块左上角X坐标（投影坐标）
    y0 = geo_transform[3]  # 小块左上角Y坐标（投影坐标）
    pixel_size_x = geo_transform[1]  # X方向像素大小（米/像素）
    pixel_size_y = abs(geo_transform[5])  # Y方向像素大小（米/像素，取绝对值）

    # 3. 影像尺寸
    width = dataset.RasterXSize  # 小块宽度（像素）
    height = dataset.RasterYSize  # 小块高度（像素）

    print(f"小块正射影像信息：")
    print(f"   - 尺寸：{width}×{height} 像素")
    print(f"   - 像素大小：{pixel_size_x:.3f}m/像素（X）, {pixel_size_y:.3f}m/像素（Y）")
    print(f"   - 左上角投影坐标：X={x0:.3f}m, Y={y0:.3f}m")
    print(f"   - 坐标系：{srs.GetAttrValue('projcs') or '地理坐标系'}（EPSG:{TARGET_EPSG}）")

    return {
        "dataset": dataset,
        "x0": x0,
        "y0": y0,
        "pixel_size": (pixel_size_x, pixel_size_y),
        "width": width,
        "height": height,
        "geo_transform": geo_transform
    }


def preprocess_image(img):
    """图像预处理（转灰度、归一化、对比度增强），确保SIFT特征提取一致性"""
    # 1. 转灰度
    if len(img.shape) == 3:
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    else:
        gray = img.copy()

    # 2. 归一化到0-255（避免亮度差异影响特征）
    gray = cv2.normalize(gray, None, 0, 255, cv2.NORM_MINMAX).astype(np.uint8)

    # 3. 直方图均衡化（增强对比度，突出细节）
    gray = cv2.equalizeHist(gray)

    return gray


def create_sift_detector():
    """创建SIFT检测器（参数与特征匹配逻辑匹配，确保稳定性）"""
    return cv2.SIFT_create(
        nfeatures=1000,  # 最大特征点数
        nOctaveLayers=3,  # 每个八度的层数
        contrastThreshold=0.04,  # 对比度阈值（过滤弱特征）
        edgeThreshold=10,  # 边缘阈值（过滤边缘特征）
        sigma=1.6  # 高斯模糊系数
    )


def match_frame_to_small_ortho(video_frame, small_ortho_img):
    """
    视频帧与指定小块正射影像配准（SIFT+RANSAC）
    返回：最佳单应性矩阵H、重投影误差、内点数
    """
    sift = create_sift_detector()

    # 1. 预处理图像并提取SIFT特征
    frame_gray = preprocess_image(video_frame)
    ortho_gray = preprocess_image(small_ortho_img)

    kp_frame, des_frame = sift.detectAndCompute(frame_gray, None)
    kp_ortho, des_ortho = sift.detectAndCompute(ortho_gray, None)

    # 检查特征提取结果
    if des_frame is None or len(des_frame) < 10:
        raise ValueError(f"视频帧特征提取失败，仅检测到{len(kp_frame) if kp_frame else 0}个关键点（需≥10个）")
    if des_ortho is None or len(des_ortho) < 10:
        raise ValueError(f"小块正射影像特征提取失败，仅检测到{len(kp_ortho) if kp_ortho else 0}个关键点（需≥10个）")

    print(f"\n特征提取结果：")
    print(f"   - 视频帧关键点：{len(kp_frame)} 个")
    print(f"   - 小块正射影像关键点：{len(kp_ortho)} 个")

    # 2. BFMatcher匹配（Lowe's Ratio Test过滤误匹配）
    bf = cv2.BFMatcher(cv2.NORM_L2, crossCheck=False)
    matches = bf.knnMatch(des_frame, des_ortho, k=2)

    # 过滤高质量匹配对（距离比<0.75）
    good_matches = []
    for m, n in matches:
        if m.distance < 0.75 * n.distance:
            good_matches.append(m)

    if len(good_matches) < 4:
        raise ValueError(f"有效匹配对不足（仅{len(good_matches)}个），无法计算单应性矩阵（需≥4个）")
    print(f"   - 有效匹配对：{len(good_matches)} 个")

    # 3. 计算单应性矩阵H（RANSAC鲁棒估计，排除外点）
    src_pts = np.float32([kp_frame[m.queryIdx].pt for m in good_matches]).reshape(-1, 1, 2)
    dst_pts = np.float32([kp_ortho[m.trainIdx].pt for m in good_matches]).reshape(-1, 1, 2)

    H, mask = cv2.findHomography(src_pts, dst_pts, cv2.RANSAC, 5.0)
    if H is None:
        raise ValueError("单应性矩阵计算失败（RANSAC未找到有效内点）")

    # 4. 计算重投影误差和内点数
    inliers_mask = mask.ravel().astype(bool)
    inliers_count = np.sum(inliers_mask)
    src_inliers = src_pts[inliers_mask]
    dst_inliers = dst_pts[inliers_mask]

    # 用内点重新拟合H（提高精度）
    H_refined, _ = cv2.findHomography(src_inliers, dst_inliers, method=0)  # 最小二乘拟合
    proj_pts = cv2.perspectiveTransform(src_inliers, H_refined)
    reprojection_error = np.mean(np.linalg.norm(dst_inliers - proj_pts, axis=2))

    print(f"配准结果：")
    print(f"   - 内点数：{inliers_count} 个")
    print(f"   - 平均重投影误差：{reprojection_error:.3f} 像素")
    print(f"   - 单应性矩阵H：\n{H_refined}")

    return H_refined, reprojection_error, inliers_count


def pixel_to_geo(target_pixel_list, H, small_geo_info):
    """
    将视频帧的目标像素坐标 → 小块正射影像像素坐标 → 地理坐标（投影+经纬度）
    参数：
        target_pixel_list：视频帧目标点列表 [(x1,y1), ...]
        H：视频帧→小块影像的单应性矩阵
        small_geo_info：小块影像地理信息（get_small_ortho_geo_info返回结果）
    返回：目标点地理坐标列表（含投影坐标和经纬度）
    """
    x0 = small_geo_info["x0"]
    y0 = small_geo_info["y0"]
    pixel_size_x, pixel_size_y = small_geo_info["pixel_size"]
    geo_transform = small_geo_info["geo_transform"]

    # 1. 坐标转换器（投影坐标EPSG:{TARGET_EPSG} → 经纬度EPSG:4326）
    proj_crs = CRS.from_epsg(TARGET_EPSG)
    wgs84_crs = CRS.from_epsg(SOURCE_EPSG)
    to_wgs84_transformer = Transformer.from_crs(proj_crs, wgs84_crs, always_xy=True)

    geo_result = []
    for (x_frame, y_frame) in target_pixel_list:
        # 2. 视频帧像素 → 小块影像像素（通过单应性矩阵H）
        frame_homogeneous = np.array([x_frame, y_frame, 1], dtype=np.float64).reshape(3, 1)
        ortho_homogeneous = H @ frame_homogeneous  # 矩阵乘法
        w = ortho_homogeneous[2, 0]

        if abs(w) < 1e-8:
            raise ValueError(f"目标点({x_frame},{y_frame})转换异常，齐次坐标w接近0")

        x_ortho = ortho_homogeneous[0, 0] / w  # 小块影像X像素坐标
        y_ortho = ortho_homogeneous[1, 0] / w  # 小块影像Y像素坐标

        # 3. 小块影像像素 → 投影坐标（地理变换）
        # 公式：X_geo = X0 + x_ortho * 像素宽度；Y_geo = Y0 - y_ortho * 像素高度（Y轴向下为正）
        X_geo = x0 + x_ortho * pixel_size_x
        Y_geo = y0 - y_ortho * pixel_size_y  # 注意：影像Y轴向下，地理Y轴向上，需减

        # 4. 投影坐标 → 经纬度（WGS84）
        lon, lat = to_wgs84_transformer.transform(X_geo, Y_geo)

        # 存储结果
        geo_result.append({
            "video_frame_pixel": (round(x_frame, 2), round(y_frame, 2)),
            "small_ortho_pixel": (round(x_ortho, 2), round(y_ortho, 2)),
            "projected_coordinate": (round(X_geo, 3), round(Y_geo, 3)),  # (X,Y) 米
            "wgs84_lonlat": (round(lon, 6), round(lat, 6))  # (经度, 纬度) 度
        })

    return geo_result


def draw_matching_result(video_frame, small_ortho_img, H, save_path="配准结果可视化.png"):
    """可视化配准结果（拼接视频帧和小块影像，绘制匹配线和转换点）"""
    # 1. 调整小块影像尺寸（与视频帧宽度一致，方便拼接）
    frame_height, frame_width = video_frame.shape[:2]
    ortho_resized = cv2.resize(small_ortho_img,
                               (frame_width, int(small_ortho_img.shape[0] * frame_width / small_ortho_img.shape[1])))
    ortho_height = ortho_resized.shape[0]

    # 2. 创建拼接画布
    canvas_height = max(frame_height, ortho_height)
    canvas_width = frame_width * 2
    canvas = np.zeros((canvas_height, canvas_width, 3), dtype=np.uint8)
    canvas[:frame_height, :frame_width] = video_frame  # 左：视频帧
    canvas[:ortho_height, frame_width:] = ortho_resized  # 右：小块影像

    # 3. 绘制目标点转换轨迹（视频帧→小块影像）
    for (x_frame, y_frame) in TARGET_PIXEL_LIST:
        # 视频帧目标点（红色）
        cv2.circle(canvas, (int(x_frame), int(y_frame)), 5, (0, 0, 255), -1)
        cv2.putText(canvas, f"目标点({int(x_frame)},{int(y_frame)})",
                    (int(x_frame) + 10, int(y_frame) - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 255), 1)

        # 转换到小块影像的点（蓝色）
        frame_homogeneous = np.array([x_frame, y_frame, 1]).reshape(3, 1)
        ortho_homogeneous = H @ frame_homogeneous
        w = ortho_homogeneous[2, 0]
        x_ortho = ortho_homogeneous[0, 0] / w
        y_ortho = ortho_homogeneous[1, 0] / w

        # 小块影像点在画布上的位置（偏移frame_width）
        x_canvas_ortho = frame_width + int(x_ortho * (frame_width / small_ortho_img.shape[1]))  # 按缩放比例调整
        y_canvas_ortho = int(y_ortho * (frame_width / small_ortho_img.shape[1]))

        cv2.circle(canvas, (x_canvas_ortho, y_canvas_ortho), 5, (255, 0, 0), -1)
        cv2.putText(canvas, f"转换点({int(x_ortho)},{int(y_ortho)})",
                    (x_canvas_ortho + 10, y_canvas_ortho - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 0, 0), 1)

        # 绘制转换连线（绿色）
        cv2.line(canvas, (int(x_frame), int(y_frame)), (x_canvas_ortho, y_canvas_ortho), (0, 255, 0), 1, cv2.LINE_AA)

    # 4. 保存并显示
    cv2.imwrite(save_path, canvas)
    print(f"\n配准可视化结果已保存至：{os.path.abspath(save_path)}")
    cv2.imshow("配准结果（左：视频帧，右：小块正射影像）", canvas)
    cv2.waitKey(0)
    cv2.destroyAllWindows()


# ------------------- 主函数（流程入口） -------------------
def main():
    start_time = time.time()
    print("=" * 50)
    print("开始指定小块正射影像配准流程")
    print("=" * 50)

    try:
        # 1. 加载数据
        print("\n1. 加载数据...")
        small_geo_info = get_small_ortho_geo_info(SMALL_ORTHO_PATH)

        # 读取小块正射影像（处理通道顺序，适配OpenCV）
        small_ortho_array = small_geo_info["dataset"].ReadAsArray()
        if len(small_ortho_array.shape) == 3:  # 多通道（GDAL默认通道在前，需转置为HWC）
            small_ortho_img = np.transpose(small_ortho_array, (1, 2, 0))
            # 若为RGBA转RGB
            if small_ortho_img.shape[2] == 4:
                small_ortho_img = cv2.cvtColor(small_ortho_img, cv2.COLOR_RGBA2BGR)
            else:
                small_ortho_img = cv2.cvtColor(small_ortho_img, cv2.COLOR_RGB2BGR)
        else:  # 单通道转BGR
            small_ortho_img = cv2.cvtColor(small_ortho_array, cv2.COLOR_GRAY2BGR)

        # 读取视频帧
        video_frame = cv2.imread(VIDEO_FRAME_PATH)
        if video_frame is None:
            raise FileNotFoundError(f"无法读取视频帧：{VIDEO_FRAME_PATH}")

        # 2. 特征配准（计算单应性矩阵H）
        print("\n2. 特征配准...")
        H, reproj_error, inliers = match_frame_to_small_ortho(video_frame, small_ortho_img)

        # 3. 目标点坐标转换（视频帧像素→地理坐标）
        print("\n3. 坐标转换...")
        geo_results = pixel_to_geo(TARGET_PIXEL_LIST, H, small_geo_info)

        # 打印转换结果
        print("\n 目标点坐标转换结果：")
        for i, res in enumerate(geo_results, 1):
            print(f"\n目标点 {i}：")
            print(f"   视频帧像素坐标：{res['视频帧像素']}")
            print(f"   小块影像像素坐标：{res['小块影像像素']}")
            print(f"   投影坐标（米）：{res['投影坐标(米)']}")
            print(f"   经纬度（度）：{res['经纬度(度)']}（经度, 纬度）")

        # 4. 可视化配准结果
        print("\n4. 可视化配准结果...")
        draw_matching_result(video_frame, small_ortho_img, H)

    except Exception as e:
        print(f"\n流程执行失败：{str(e)}")
        import traceback
        traceback.print_exc()

    total_time = time.time() - start_time
    print(f"\n⏱总耗时：{total_time:.2f}秒")
    print("=" * 50)


if __name__ == "__main__":
    main()