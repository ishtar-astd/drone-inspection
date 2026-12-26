import numpy as np
from sort.sort import *
import threading
import time
import cv2
from ultralytics import YOLO
import logging
import os
from app01.stream_status import stream_status, status_lock
import onnxruntime as ort

logger = logging.getLogger(__name__)

APP01_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIRST_MODEL_PATH = os.path.join(APP01_DIR, "yolov8s.pt")  # 人员检测模型
MODEL_PATH = os.path.join(APP01_DIR, "car_best.pt")  # 车辆检测模型

# 加载两个模型并设置为全局变量
person_model = YOLO(FIRST_MODEL_PATH)
vehicle_model = YOLO(MODEL_PATH)

CLASS_NAMES = {
    "car": 0,
    "bus": 1,
    "truck": 2,
    "van": 3
}

pictures_dir = "pictures"
if not os.path.exists(pictures_dir):
    os.makedirs(pictures_dir)


class DetectionEngine:
    frame_counter = 1
    counter_lock = threading.Lock()  # 线程锁，保证计数器安全
    process_interval = 2  # 每1帧处理一次
    current_frame_idx = 0  # 帧索引，用于控制处理频率

    # 模型切换相关参数
    current_model = "vehicle"  # 当前使用的模型: "vehicle" 或 "person"

    # 全局计数器 - 包含人员和车辆计数
    total_count = {
        'car': 0,
        'van': 0,
        'bus': 0,
        'truck': 0,
        "total": 0,
        "illegally_car": 0,  # 非法车辆计数
    }

    # 已计数的目标ID - 区分人员和车辆
    counted_ids = {
        'car': set(),
        'van': set(),
        'bus': set(),
        'truck': set(),
    }

    # 下次任务重置
    @classmethod
    def reset_stats(cls):
        with cls.counter_lock:
            for k in cls.total_count:
                cls.total_count[k] = 0
            for k in cls.counted_ids:
                cls.counted_ids[k] = set()
            cls.frame_counter = 1
            cls.current_frame_idx = 0
            cls.last_switch_time = 0
            cls.current_model = "vehicle"

    def __init__(self, initial_model="vehicle"):
        """
        初始化检测引擎
        initial_model: 初始使用的模型 "vehicle" 或 "person"
        switch_interval: 模型切换间隔(秒)
        """
        self.current_model = initial_model
        self.last_switch_time = time.time()

        # 初始化SORT跟踪器
        self.vehicle_tracker = Sort(max_age=15, min_hits=3, iou_threshold=0.3)

        # 车辆检测参数 - 使用CPU，保留原有类别ID
        self.vehicle_params = {
            'conf': 0.4,  # 提高置信度阈值减少误检
            'iou': 0.5,  # NMS阈值
            'imgsz': [384, 640],  # 输入尺寸
            'classes': [CLASS_NAMES["car"], CLASS_NAMES["bus"], CLASS_NAMES["truck"], CLASS_NAMES["van"]],  # 车辆类别(0-3)
            'device': "cpu",  # 使用CPU
            'half': False,  # 不使用FP16
            'show': False  # 关闭实时显示
        }

    def process_frame(self, frame):
        """
        处理帧并返回处理结果，控制处理频率和模型切换
        frame: 原始帧
        return: (处理后的帧, 检测到的类别列表, 是否进行了模型推理, 当前模型)
        """
        processed_frame, detected_objects = self.process_frame_vehicle(frame)

        return processed_frame, detected_objects, True, self.current_model


    def process_frame_vehicle(self, frame):
        """使用车辆模型处理单帧图像，包含跟踪和计数"""
        annotated_frame = frame.copy()
        detected_objects = []

        # 检测车辆
        results = vehicle_model(frame, **self.vehicle_params)

        # 防御性检查
        if not results or len(results) == 0:
            logger.debug("车辆检测未获取到结果")
            return frame, []

        try:
            boxes = results[0].boxes
            if not hasattr(boxes, 'cls') or boxes.cls is None:
                logger.debug("车辆检测结果中没有类别信息")
                return frame, []

            classes = boxes.cls.int().cpu().tolist()
            confs = boxes.conf.cpu().tolist()

            # 准备跟踪器输入格式 [x1, y1, x2, y2, conf]
            dets = []
            for i, box in enumerate(boxes.xyxy.cpu().numpy()):
                dets.append([box[0], box[1], box[2], box[3], confs[i]])

            if dets:
                # 使用SORT跟踪
                track_bbs_ids = self.vehicle_tracker.update(np.array(dets))

                # 绘制检测框和跟踪ID
                for track in track_bbs_ids:
                    x1, y1, x2, y2, track_id = track
                    x1, y1, x2, y2, track_id = int(x1), int(y1), int(x2), int(y2), int(track_id)

                    # 获取类别ID (0-3)
                    class_id = self._get_class_id_from_track(track_id, classes, boxes.xyxy.cpu().numpy())
                    if class_id is None:
                        continue

                    # 获取类别名称
                    class_name = None
                    for name, id in CLASS_NAMES.items():
                        if id == class_id and name != "person":
                            class_name = name
                            break
                    class_name = class_name or "unknown"

                    # 直接计数，不使用计数线
                    with self.counter_lock:
                        if track_id not in self.counted_ids[class_name]:
                            self.total_count[class_name] += 1
                            self.total_count['total'] += 1
                            self.counted_ids[class_name].add(track_id)
                        logger.info(f"检测到{class_name}: ID={track_id}, 总数={self.total_count[class_name]}")

                    # 绘制跟踪框和ID - 绿色框表示车辆检测
                    color = (0, 255, 0)
                    cv2.rectangle(annotated_frame, (x1, y1), (x2, y2), color, 2)
                    cv2.putText(annotated_frame, f"{class_name}:{track_id}", (x1, y1 - 10),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)

                    detected_objects.append(class_id)  # 返回车辆类别ID (0-3)

        except Exception as e:
            logger.error(f"解析车辆检测数据失败: {e}")
            return annotated_frame, []

        # 显示统计信息
        vehicle_stats = ", ".join(
            [f"{k}: {v}" for k, v in self.total_count.items() if k in ['car', 'van', 'bus', 'truck']])
        cv2.putText(annotated_frame,
                    f"Vehicles: {vehicle_stats}",
                    (10, 30),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)

        # 保存关键帧（当检测到车辆时）
        if detected_objects and (len(detected_objects) > 1):
            with status_lock:
                timestamp = int(time.time())
                save_path = os.path.join(stream_status.image_path, f"vehicle_keyframe_{timestamp}.jpg")
                cv2.imwrite(save_path, annotated_frame)
                logger.debug(f"车辆关键帧保存成功: {save_path}")

        self.frame_counter += 1
        return annotated_frame, detected_objects

    def _get_class_id_from_track(self, track_id, classes, boxes):
        """将跟踪ID与检测类别关联起来"""
        if not hasattr(self.vehicle_tracker, 'trackers'):
            return None

        for i, tracker in enumerate(self.vehicle_tracker.trackers):
            if tracker.id == track_id:
                # 找到最近的检测框
                min_dist = float('inf')
                best_class = None

                for j, box in enumerate(boxes):
                    # 计算中心点距离
                    track_center = ((tracker.kf.x[0] + tracker.kf.x[2]) / 2,
                                    (tracker.kf.x[1] + tracker.kf.x[3]) / 2)
                    box_center = ((box[0] + box[2]) / 2, (box[1] + box[3]) / 2)

                    dist = ((track_center[0] - box_center[0]) ** 2 +
                            (track_center[1] - box_center[1]) ** 2) ** 0.5

                    if dist < min_dist:
                        min_dist = dist
                        best_class = classes[j]

                return best_class
        return None