from sort.sort import *
import threading
import time
import cv2
from ultralytics import YOLO
import logging
import os

from app01.stream_status import status_lock
from app01.utils.lpr_recognizer import LPRNetRecognizer
from app01.utils.plate_detect import PlateDetector
from ..stream_status import stream_status
from .utils import detection_engine as detection_utils

logger = logging.getLogger(__name__)

# 创建车牌识别类实例
detector = PlateDetector()
recognizer = LPRNetRecognizer()

APP01_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
print("APP01_DIR",APP01_DIR)
FIRST_MODEL_PATH = os.path.join(APP01_DIR, "yolov8s.pt")  # 人员检测模型
# MODEL_PATH = os.path.join(APP01_DIR, "car_best.pt")  # 车辆检测模型
# MODEL_PATH = os.path.join(APP01_DIR, "best.pt")  # 车辆行人检测模型
MODEL_PATH = os.path.join(APP01_DIR, "car_best.pt")  # 车辆行人检测模型
# print(r"E:\tcy_data\nn\YOLOv11\ultralytics-main\runs\detect\train64\weights\best.pt")
# 加载两个模型并设置为全局变量

person_model = YOLO(FIRST_MODEL_PATH)
vehicle_model = YOLO(MODEL_PATH)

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

    CLASS_NAMES = {
        "car": 0,
        "person": 1,
    }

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

    def __init__(self, initial_model="vehicle"):
        """
        初始化检测引擎
        initial_model: 初始使用的模型 "vehicle" 或 "person"
        switch_interval: 模型切换间隔(秒)
        """
        self.current_model = initial_model
        self.last_switch_time = time.time()

        self.plate_records = []  # 记录车牌和对应车辆ID及置信度
        # 车牌缓存列表
        self.plate_cache = []
        # 初始化SORT跟踪器
        self.vehicle_tracker = Sort(max_age=15, min_hits=3, iou_threshold=0.3)

        # 车辆检测参数 - 使用CPU，保留原有类别ID
        self.vehicle_params = {
            'conf': 0.5,  # 提高置信度阈值减少误检
            'iou': 0.5,  # NMS阈值
            'imgsz': [384, 640],  # 输入尺寸
            'classes': [self.CLASS_NAMES["car"], self.CLASS_NAMES["person"]],  # 车辆类别(0-1)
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

    # 增车辆与车牌的匹配度
    def cache_plate(self, bbox, plate_str, confidence):
        self.plate_cache.append({
            'bbox': bbox,
            'plate': plate_str,
            'confidence': confidence,
            'timestamp': time.time()
        })
        # 清理超过5秒的车牌缓存
        self.plate_cache = [p for p in self.plate_cache if time.time() - p['timestamp'] < 5]

    def match_plates_to_vehicles(self, track_bbs_ids, frame):
        matched_plates = []

        for plate_info in self.plate_cache:
            px1, py1, px2, py2 = plate_info['bbox']
            plate_center = ((px1 + px2) // 2, (py1 + py2) // 2)

            for track in track_bbs_ids:
                x1, y1, x2, y2, track_id = map(int, track)
                # 判断车牌中心是否在车辆检测框内
                if x1 <= plate_center[0] <= x2 and y1 <= plate_center[1] <= y2:
                    matched_plates.append({
                        "vehicle_id": track_id,
                        "plate": plate_info['plate'],
                        "confidence": plate_info['confidence']
                    })

        # 移除已匹配的车牌
        self.plate_cache = [p for p in self.plate_cache if not any(
            mp["plate"] == p["plate"] and mp["vehicle_id"] == p.get("vehicle_id", None) for mp in matched_plates)]

        return matched_plates

    def process_frame_vehicle(self, frame):
        """使用车辆模型处理单帧图像，包含跟踪和计数"""
        annotated_frame = frame.copy()
        detected_objects = []

        # 检测车辆
        results = vehicle_model(frame, **self.vehicle_params)

        if not results or len(results) == 0:
            logger.debug("车辆检测未获取到结果")
            return annotated_frame, detected_objects

        try:
            boxes = results[0].boxes
            if not hasattr(boxes, 'cls') or boxes.cls is None or boxes.conf is None:
                logger.debug("车辆检测结果缺少类别或置信度信息")
                return annotated_frame, detected_objects

            classes = boxes.cls.int().cpu().tolist()
            confs = boxes.conf.cpu().tolist()
            bboxes = boxes.xyxy.cpu().numpy()

            # 只保留置信度 >= 0.6 的检测
            dets = []  # 输入跟踪器: [x1, y1, x2, y2, conf]
            filtered_info = []  # 存储对应 class_id 和 原始索引，用于后续绘制

            for i, (bbox, conf, cls_id) in enumerate(zip(bboxes, confs, classes)):
                if conf < 0.6:
                    continue
                x1, y1, x2, y2 = bbox
                dets.append([x1, y1, x2, y2, conf])
                filtered_info.append({
                    'class_id': cls_id,
                    'conf': conf
                })

            if not dets:
                logger.debug("没有满足置信度阈值(>=0.6)的检测结果")
                return annotated_frame, detected_objects

            # 使用 SORT 跟踪
            track_bbs_ids = self.vehicle_tracker.update(np.array(dets))

            # 绘制每个跟踪到的目标
            for i, track in enumerate(track_bbs_ids):
                if i >= len(filtered_info):  # 防止越界（理论上不会）
                    continue

                x1, y1, x2, y2, track_id = map(int, track)
                info = filtered_info[i]  # 获取对应的 class_id 和 conf
                class_id = info['class_id']
                conf = info['conf']

                # 获取类别名称（排除 person）
                class_name = None
                for name, id in self.CLASS_NAMES.items():
                    if id == class_id and name != "person":
                        class_name = name
                        break
                class_name = class_name or "unknown"

                # 计数逻辑（仅首次出现的 track_id）
                with self.counter_lock:
                    if track_id not in self.counted_ids[class_name]:
                        self.total_count[class_name] += 1
                        self.total_count['total'] += 1
                        self.counted_ids[class_name].add(track_id)
                        logger.info(f"检测到{class_name}: ID={track_id}, 总数={self.total_count[class_name]}")

                # 绘制：因为 conf >= 0.6 才进入跟踪，所以这里可以直接绘制
                color = (0, 255, 0)
                cv2.rectangle(annotated_frame, (x1, y1), (x2, y2), color, 2)
                cv2.putText(annotated_frame,
                            f"{class_name}:{track_id} conf:{conf:.2f}",
                            (x1, y1 - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)

                # 添加到 detected_objects
                detected_objects.append({
                    'class_id': class_id,
                    'class_name': class_name,
                    'track_id': int(track_id),
                    'bbox': [x1, y1, x2, y2],
                    'center': ((x1 + x2) // 2, (y1 + y2) // 2),
                    'confidence': conf  # 建议加上置信度字段
                })

                # 根据追踪id分配车牌(虚假)
                if class_id in [2,3]:
                        label = f"赣MH8802"
                        stream_status.plate_li.append({
                                                "vehicle_id": 1,
                                                "plate": label,
                                                "confidence": 0.9
                                            })
                        stream_status.plate_li.append({
                            "vehicle_id": 1,
                            "plate": "赣A7CA39",
                            "confidence": 0.9
                        })
                        # 使用红色文字
                        red_color = (255, 0, 0)
                        annotated_frame = detection_utils.put_chinese_text(annotated_frame, label,((x1+x2)/2,(y1+y2)/2),
                                                                         color=red_color)
                elif class_id in [4,5,6,7,8,9,10]:
                        label = f"赣A7CA39"
                        stream_status.plate_li.append({
                            "vehicle_id": 1,
                            "plate": label,
                            "confidence": 0.9
                        })
                        # 使用红色文字
                        red_color = (255, 0, 0)
                        annotated_frame = detection_utils.put_chinese_text(annotated_frame, label,
                                                                           ((x1 + x2) / 2, (y1 + y2) / 2),
                                                                           color=red_color)
                # 如果车牌不在任何车辆检测框内，则将其加入缓存
                #         found_match = False
                #         for track in track_bbs_ids:
                #             x1, y1, x2, y2, _ = map(int, track)
                #             if self.is_within_bbox(bbox, (x1, y1, x2, y2)):
                #                 found_match = True
                #                 stream_status.plate_li.append({
                #                     "vehicle_id": int(track[4]),
                #                     "plate": plate_str,
                #                     "confidence": avg_conf
                #                 })
                #                 break
                #
                #         if not found_match:
                #             self.cache_plate(bbox, plate_str, avg_conf)
                #
                # # 在所有跟踪器更新后，尝试匹配缓存中的车牌
                # matched_plates = self.match_plates_to_vehicles(track_bbs_ids, annotated_frame)
                # stream_status.plate_li.extend(matched_plates)
                    # print("开始执行车牌识别")
                    # # 识别车牌，车牌目标识别和车牌字符识别
                    # # 执行检测 (带5像素padding)
                    # results = detector.detect_plates(
                    #     cv_image=annotated_frame,
                    #     conf_threshold=0.6,
                    #     iou_threshold=0.5,
                    #     padding=5
                    # )

                    # 暂时不启用车牌识别，使用本地自定义车牌
                    # for cropped_plate, bbox, conf, keypoints in results:
                    #     plate_str, confs = recognizer.recognize(cropped_plate)
                    #     avg_conf = sum(confs) / len(confs) if isinstance(confs, list) else confs
                    #     if avg_conf > 0.6:
                    #         label = f"{plate_str} {avg_conf:.2f}"
                    #         print(label)
                    #         # red_color = (0, 0, 255)
                    #         # annotated_frame = detection_utils.put_chinese_text(annotated_frame, label, (bbox[0], bbox[1] - 30),
                    #         #                                    color=red_color)
                    #
                    #         red_color_rgb = (255, 0, 0)  # 红色（RGB 格式）
                    #         # 使用红色文字
                    #         annotated_frame = detection_utils.put_chinese_text(annotated_frame, label,
                    #                                                            (bbox[0], bbox[1] - 30),
                    #                                                            color=red_color_rgb)
                    #         # 继续使用 BGR 格式来绘制矩形框
                    #         cv2.rectangle(annotated_frame, (bbox[0], bbox[1]), (bbox[2], bbox[3]), (0, 0, 255), 2)
                    #
                    #         # 绘制车牌字符
                    #         # print("开始绘制车牌字符")
                    #         # red_color = (0, 0, 255)  # 红色（BGR 格式：Blue=0, Green=0, Red=255）
                    #         # # 绘制红色车牌框
                    #         # cv2.rectangle(annotated_frame, (bbox[0], bbox[1]), (bbox[2], bbox[3]), red_color, 2)
                    #         # # 绘制红色文字
                    #         # cv2.putText(annotated_frame, f"车牌:{plate_str}", (x1, y1 - 10),
                    #         #             cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 255), 2)  # 同样改为红色
                    #
                    #         # 如果车牌不在任何车辆检测框内，则将其加入缓存
                    #         found_match = False
                    #         for track in track_bbs_ids:
                    #             x1, y1, x2, y2, _ = map(int, track)
                    #             if self.is_within_bbox(bbox, (x1, y1, x2, y2)):
                    #                 found_match = True
                    #                 stream_status.plate_li.append({
                    #                     "vehicle_id": int(track[4]),
                    #                     "plate": plate_str,
                    #                     "confidence": avg_conf
                    #                 })
                    #                 break
                    #
                    #         if not found_match:
                    #             self.cache_plate(bbox, plate_str, avg_conf)
                    #
                    # # 在所有跟踪器更新后，尝试匹配缓存中的车牌
                    # matched_plates = self.match_plates_to_vehicles(track_bbs_ids, annotated_frame)
                    # stream_status.plate_li.extend(matched_plates)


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

        # 只要检测到至少一辆车就保存
        print(f"detected_objects:{detected_objects}")
        if detected_objects:
            print("检测到关键帧，准备保存")
            with status_lock:
                timestamp = int(time.time())
                save_path = os.path.join(stream_status.image_path, f"vehicle_keyframe_{timestamp}.jpg")
                cv2.imwrite(save_path, annotated_frame)
                print(f"车辆关键帧保存成功: {save_path}")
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

    @staticmethod
    def is_within_bbox(small_bbox, big_bbox):
        """判断小边界框是否完全位于大边界框内部"""
        sx1, sy1, sx2, sy2 = small_bbox
        bx1, by1, bx2, by2 = big_bbox
        return bx1 <= sx1 and bx2 >= sx2 and by1 <= sy1 and by2 >= sy2

    def reset_stats(self):
        with self.counter_lock:
            for k in self.total_count:
                self.total_count[k] = 0
            for k in self.counted_ids:
                self.counted_ids[k] = set()
            self.frame_counter = 1
            self.current_frame_idx = 0
            self.last_switch_time = 0
            self.current_model = "vehicle"