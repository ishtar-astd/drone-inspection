from typing import List, Tuple
import cv2
import numpy as np

def perspective_transform_plate(img: np.ndarray, points: List[Tuple[float, float]]) -> np.ndarray:

    """
    对图像中的车牌区域进行透视变换。
    参数:
        img: 原图像 (BGR)
        points: 四个点 [(x1, y1), (x2, y2), (x3, y3), (x4, y4)]，顺时针排列
    返回:
        透视变换后的车牌图像（np.ndarray），如果失败则返回 None
    """
    if img is None or len(points) != 4:
        print("完蛋")
        return None
    try:
        pts_src = np.array(points, dtype='float32')
        # 计算宽高
        width_top = np.linalg.norm(pts_src[3] - pts_src[2])    # 右上 - 左上
        width_bottom = np.linalg.norm(pts_src[0] - pts_src[1]) # 右下 - 左下
        height_left = np.linalg.norm(pts_src[1] - pts_src[2])  # 左下 - 左上
        height_right = np.linalg.norm(pts_src[0] - pts_src[3]) # 右下 - 右上
        max_width = int(max(width_top, width_bottom))
        max_height = int(max(height_left, height_right))
        # 映射目标坐标
        pts_dst = np.array([
            [max_width - 1, max_height - 1],  # 右下
            [0, max_height - 1],             # 左下
            [0, 0],                         # 左上
            [max_width - 1, 0]              # 右上
        ], dtype='float32')
        M = cv2.getPerspectiveTransform(pts_src, pts_dst)
        warped = cv2.warpPerspective(img, M, (max_width, max_height))
        return warped
    except Exception as e:
        print(f"[透视变换错误] {e}")
        print("完蛋")
        return None
if __name__ == '__main__':
    # 假设你已经有了 img
    img = cv2.imread('E:\\tcy_data\FullStack\Django\DJI_yolo\Algorithm\img.png')

    # 已知两个角点
    top_left = (1027, 617)
    bottom_right = (1302, 792)

    # 推算出其余两个角点
    top_right = (bottom_right[0], top_left[1])
    bottom_left = (top_left[0], bottom_right[1])

    # 构造四个点
    points = [top_left, top_right, bottom_right, bottom_left]

    # 调用图像校正函数
    corrected_img = perspective_transform_plate(img, points)
    if corrected_img is not None:
        # 显示原图和变换后的图像
        cv2.imshow("Original Image", img)
        cv2.imshow("Corrected Image", corrected_img)

        # 保存结果到文件
        output_path = r'E:\tcy_data\FullStack\Django\DJI_yolo\Algorithm\corrected_img.png'
        cv2.imwrite(output_path, corrected_img)
        print(f"已保存校正后的图像到 {output_path}")

        # 等待按键并关闭窗口
        cv2.waitKey(0)
        cv2.destroyAllWindows()
    else:
        print("透视变换失败")