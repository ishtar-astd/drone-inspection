from ultralytics import YOLO

# 导出人员检测模型
model = YOLO(r"E:\tcy_data\FullStack\Django\DJI_yolo\app01\yolov8s.pt")
model.export(format="onnx", imgsz=[384, 640])

# 导出车辆检测模型
model = YOLO(r"E:\tcy_data\FullStack\Django\DJI_yolo\app01\car_best.pt")
model.export(format="onnx", imgsz=[384, 640])