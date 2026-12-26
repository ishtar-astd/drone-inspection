import time
from ultralytics import YOLO
from typing import List, Tuple
import numpy as np
import cv2
# from .lpr_recognizer import LPRNetRecognizer
from app01.utils.lpr_recognizer import LPRNetRecognizer
from PIL import ImageDraw, ImageFont
from PIL import Image
from pathlib import Path


# 获取当前文件所在目录
current_dir = Path(__file__).resolve().parent

# 使用相对路径构造完整路径
plate_path = current_dir.parent / "models" / "plate_detect_pose.pt"
LPRNet_path = current_dir.parent / "models" / "Final_LPRNet_model_1.pth"
platech_path = current_dir.parent / "models" / "platech.ttf"

class PlateDetector:
    def __init__(self):
        """
        专为OpenCV图像设计的车牌检测器
        Args:
            model_path: YOLO模型路径 (默认 weights/plate_detect.pt)
        """
        self.model = YOLO(plate_path)
        self.lpr = LPRNetRecognizer(str(LPRNet_path))
        self.font_ch = ImageFont.truetype(str(platech_path), 20, 0)

    def perspective_transform_plate(self, img: np.ndarray, points: List[Tuple[float, float]]) -> np.ndarray:
        """
        对图像中的车牌区域进行透视变换。

        参数:
            img: 原图像 (BGR)
            points: 四个点 [(x1, y1), (x2, y2), (x3, y3), (x4, y4)]，顺时针排列

        返回:
            透视变换后的车牌图像（np.ndarray），如果失败则返回 None
        """
        if img is None or len(points) != 4:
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
                [0, max_height - 1],              # 左下
                [0, 0],                           # 左上
                [max_width - 1, 0]                # 右上
            ], dtype='float32')

            M = cv2.getPerspectiveTransform(pts_src, pts_dst)
            warped = cv2.warpPerspective(img, M, (max_width, max_height))
            return warped

        except Exception as e:
            print(f"[透视变换错误] {e}")
            return None

    def detect_plates(
            self,
            cv_image: np.ndarray,
            conf_threshold: float = 0.5,
            iou_threshold: float = 0.5,
            padding: int = 0
    ) -> List[Tuple[np.ndarray, List[int], float, List[Tuple[float, float]]]]:
        """
        检测车牌并返回裁剪图像、坐标、置信度和关键点列表

        Returns:
            List of (cropped_plate, [x1, y1, x2, y2], confidence, keypoints)
        """
        # 输入验证
        if not isinstance(cv_image, np.ndarray) or cv_image.ndim != 3 or cv_image.shape[2] != 3:
            raise ValueError("Input must be a BGR image (H,W,3) from cv2.imread()")

        results = self.model.predict(
            cv_image,
            conf=conf_threshold,
            iou=iou_threshold,
            verbose=False,
            imgsz=640
        )

        detections = []
        img_height, img_width = cv_image.shape[:2]

        for result in results:
            boxes = result.boxes
            keypoints_xy = result.keypoints.xy if result.keypoints else None

            if boxes is None or keypoints_xy is None:
                continue

            for i in range(len(boxes)):
                box = boxes[i]
                keypoints = keypoints_xy[i].cpu().numpy()  # (num_keypoints, 2)
                keypoints_list: list[tuple[float, float]] = [
                    (float(kp[0]), float(kp[1])) for kp in keypoints if len(kp) >= 2
                ]

                # 获取坐标并扩展padding
                x1, y1, x2, y2 = self._apply_padding(
                    box.xyxy[0].int().tolist(),
                    padding,
                    img_width,
                    img_height
                )

                # 裁剪图像
                cropped = self.perspective_transform_plate(img = cv_image, points = keypoints_list)

                if cropped.size == 0:
                    continue

                detections.append((
                    cropped,
                    [x1, y1, x2, y2],
                    float(box.conf[0]),
                    keypoints_list
                ))

        return detections

    def _apply_padding(
            self,
            coords: np.ndarray,
            padding: int,
            img_width: int,
            img_height: int
    ) -> Tuple[int, int, int, int]:
        """处理padding并确保坐标不越界"""
        x1, y1, x2, y2 = coords
        x1 = max(0, x1 - padding)
        y1 = max(0, y1 - padding)
        x2 = min(img_width, x2 + padding)
        y2 = min(img_height, y2 + padding)
        return x1, y1, x2, y2

    @staticmethod
    def draw_results(
            cv_image: np.ndarray,
            detections: List[Tuple[np.ndarray, List[int], float]],
            box_color: Tuple[int, int, int] = (0, 255, 0),
            thickness: int = 2
    ) -> np.ndarray:
        """
        可视化检测结果 (直接修改输入图像)

        Args:
            cv_image: 原始BGR图像
            detections: detect_plates()的输出
            box_color: BGR颜色元组
            thickness: 框线粗细

        Returns:
            绘制后的图像 (与输入为同一对象)
        """
        for _, (x1,y1,x2,y2), conf, keypoints in detections:
            cv2.rectangle(cv_image, (x1,y1), (x2,y2), box_color, thickness)
            cv2.putText(
                cv_image, f"{conf:.2f}",
                (x1, y1-10),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.5, box_color, thickness
            )
            # 绘制关键点
            for (x, y) in keypoints:
                cv2.circle(cv_image, (int(x), int(y)), 3, (0, 0, 255), -1)
        return cv_image

if __name__ == '__main__':

    detector = PlateDetector()

    img = cv2.imread(r"C:\Users\wyk31\Desktop\plate_test.jpg")
    results = detector.detect_plates(img)
    for cropped, location_li, conf, keypoint_li in results:


        # cropped,裁剪图像
        # [x1, y1, x2, y2],
        # float(box.conf[0]),
        # keypoints_list
        print(f"检测到 {len(results)} 个车牌")
        print(img[0])
        results[0]

        # 绘制检测结果
        drawn_img = detector.draw_results(img, results)

        # 显示图像（可选）
        cv2.imshow("检测结果", drawn_img)
        cv2.waitKey(0)
        cv2.destroyAllWindows()

        # 保存绘制后的图像
        output_path = r"C:\Users\wyk31\Desktop\cropped_plate_result.jpg"
        cv2.imwrite(output_path, cropped)
        print(f"检测结果已保存至: {output_path}")

