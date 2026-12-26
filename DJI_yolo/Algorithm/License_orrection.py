import cv2
import numpy as np

# 加载图片
img = cv2.imread(r"C:\Users\wyk31\Desktop\cropped_target_1.jpg")

# 灰度处理
gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

# 使用自适应阈值二值化处理
binary = cv2.adaptiveThreshold(gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY_INV, 11, 2)

# 边缘检测
edges = cv2.Canny(binary, 50, 150)

# 查找轮廓
contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

for contour in contours:
    # 根据面积筛选轮廓
    if cv2.contourArea(contour) > 100:  # 提高面积阈值以减少小轮廓的干扰
        epsilon = 0.05 * cv2.arcLength(contour, True)  # 调整逼近精度
        approx = cv2.approxPolyDP(contour, epsilon, True)

        # 找到近似为四边形的轮廓
        if len(approx) == 4:
            pts = np.float32(approx)
            width, height = 400, 100  # 目标宽高
            dst = np.float32([[0, 0], [width, 0], [width, height], [0, height]])
            M = cv2.getPerspectiveTransform(pts, dst)
            corrected_plate = cv2.warpPerspective(img, M, (width, height))
            cv2.imshow('Corrected Plate', corrected_plate)
            cv2.waitKey(0)
            cv2.destroyAllWindows()
        else:
            print("未找到四个角")
    else:
        print("轮廓面积小于设定阈值")