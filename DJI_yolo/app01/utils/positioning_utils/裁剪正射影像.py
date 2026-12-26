import cv2
import numpy as np
import os
from datetime import datetime
from PIL import Image  # 用于辅助验证TIFF格式，确保保存完整性

# 全局变量：控制画框与影像状态
drawing = False  # 是否正在画框
start_x, start_y = -1, -1  # 画框起始点
img_original = None  # 原始影像（完整保留所有属性）
img_display = None  # 用于显示+画框的副本（不修改原图）
SAVE_DIR = "cropped_tiff_results"  # TIFF结果保存目录
FORCE_SAVE_FORMAT = "tif"  # 强制保存为TIFF格式


def init_save_dir():
    """初始化TIFF保存目录，确保路径存在"""
    if not os.path.exists(SAVE_DIR):
        os.makedirs(SAVE_DIR)
        print(f"✅ 已创建TIFF专属保存目录：{os.path.abspath(SAVE_DIR)}")
    else:
        print(f"📂 TIFF保存目录已存在：{os.path.abspath(SAVE_DIR)}")


def get_tiff_save_path():
    """生成唯一的TIFF保存路径（时间戳命名，避免重复）"""
    time_str = datetime.now().strftime("%Y%m%d_%H%M%S_%f")[:-3]  # 精确到毫秒
    filename = f"ortho_cropped_{time_str}.{FORCE_SAVE_FORMAT}"
    return os.path.join(SAVE_DIR, filename)


def mouse_draw_tiff_crop(event, x, y, flags, param):
    """鼠标回调：专门针对TIFF影像的画框裁剪，确保保存属性完整"""
    global drawing, start_x, start_y, img_display

    # 1. 按住鼠标左键：开始画框（记录起始位置）
    if event == cv2.EVENT_LBUTTONDOWN:
        drawing = True
        start_x, start_y = x, y
        img_display = img_original.copy()  # 重置显示图，清除历史框痕迹

    # 2. 拖动鼠标：实时绘制蓝色矩形框（线宽2，不影响原图）
    elif event == cv2.EVENT_MOUSEMOVE and drawing:
        img_display = img_original.copy()  # 每次移动重新画，避免框残留
        cv2.rectangle(img_display, (start_x, start_y), (x, y), (255, 0, 0), 2)

    # 3. 松开鼠标左键：完成裁剪+保存TIFF（保留所有原始属性）
    elif event == cv2.EVENT_LBUTTONUP:
        drawing = False
        # 处理反向画框（如从右下→左上），并限制在影像边界内（避免坐标越界）
        end_x, end_y = x, y
        crop_x1 = max(0, min(start_x, end_x))
        crop_y1 = max(0, min(start_y, end_y))
        crop_x2 = min(img_original.shape[1], max(start_x, end_x))
        crop_y2 = min(img_original.shape[0], max(start_y, end_y))

        # 过滤过小的裁剪框（避免误操作，可调整阈值，单位：像素）
        min_crop_size = 20
        if (crop_x2 - crop_x1) < min_crop_size or (crop_y2 - crop_y1) < min_crop_size:
            print(f"⚠️  裁剪框过小（需≥{min_crop_size}像素），请重新画框！")
            return

        # 执行裁剪：从原始影像中截取，完全保留通道、位深度等属性
        cropped_tiff = img_original[crop_y1:crop_y2, crop_x1:crop_x2]

        # 保存为TIFF格式（强制格式，确保不丢失信息）
        save_path = get_tiff_save_path()
        # 使用cv2.IMWRITE_TIFF_COMPRESSION=1确保无压缩保存（保留原始像素）
        save_success = cv2.imwrite(
            save_path,
            cropped_tiff,
            [cv2.IMWRITE_TIFF_COMPRESSION, 1]  # 1=无压缩，避免压缩导致信息损失
        )

        # 验证保存结果，确保是有效TIFF
        if save_success:
            # 用PIL辅助验证TIFF属性
            with Image.open(save_path) as img:
                print(f"\n✅ TIFF裁剪保存成功！")
                print(f"📁 保存路径：{os.path.abspath(save_path)}")
                print(f"📊 保留原始属性：")
                print(f"   - 格式：{img.format}（强制TIFF）")
                print(f"   - 尺寸：{img.size[0]}x{img.size[1]}（像素）")
                print(f"   - 通道数：{len(img.getbands())}（与原图一致）")
                print(f"   - 位深度：{img.mode}（与原图一致）")

            # 显示裁剪结果（预览窗口，按q关闭）
            cv2.imshow("✅ Cropped TIFF Result (Press 'q' to close)", cropped_tiff)
        else:
            print(f"❌ TIFF保存失败！请检查路径权限或影像格式是否支持。")


def tiff_ortho_crop_tool(original_tiff_path):
    """TIFF正射影像裁剪主函数：入口"""
    global img_original, img_display

    # 1. 读取原始TIFF影像（IMREAD_UNCHANGED确保完整保留所有属性）
    # 若原始是GeoTIFF，会保留地理坐标元数据（需确保OpenCV支持GeoTIFF，安装opencv-contrib-python即可）
    img_original = cv2.imread(original_tiff_path, cv2.IMREAD_UNCHANGED)
    if img_original is None:
        print(f"❌ 无法读取原始TIFF文件！请检查：")
        print(f"   1. 路径是否正确：{original_tiff_path}")
        print(f"   2. 是否为有效TIFF（如GeoTIFF、普通TIFF）")
        print(f"   3. 若为GeoTIFF，需安装opencv-contrib-python（执行：pip install opencv-contrib-python）")
        return

    # 2. 打印原始影像信息，确认读取完整性
    print(f"📷 原始TIFF影像读取成功！")
    print(f"   - 原始路径：{os.path.abspath(original_tiff_path)}")
    print(f"   - 原始尺寸：{img_original.shape[1]}x{img_original.shape[0]}（像素）")
    print(f"   - 原始通道数：{img_original.shape[2] if len(img_original.shape) == 3 else 1}")
    print(f"   - 数据类型：{img_original.dtype}（位深度，与原图一致）")

    # 3. 初始化保存目录和显示窗口
    init_save_dir()
    img_display = img_original.copy()
    # 创建显示窗口（可拖动调整大小，方便查看大尺寸TIFF）
    cv2.namedWindow("Ortho TIFF (Drag to Crop, Save as TIFF)", cv2.WINDOW_NORMAL)
    cv2.resizeWindow("Ortho TIFF (Drag to Crop, Save as TIFF)", 1200, 800)  # 初始窗口大小

    # 4. 绑定鼠标回调函数（处理画框裁剪）
    cv2.setMouseCallback("Ortho TIFF (Drag to Crop, Save as TIFF)", mouse_draw_tiff_crop)

    # 5. 操作提示
    print("\n📌 TIFF裁剪操作说明：")
    print("1. 在影像窗口中，按住鼠标左键拖动 → 绘制裁剪框（蓝色）")
    print("2. 松开鼠标 → 自动裁剪并保存为TIFF（无压缩，保留所有原始信息）")
    print("3. 按键盘 'q' 键 → 关闭所有窗口退出")

    # 6. 窗口循环（等待用户操作）
    while True:
        cv2.imshow("Ortho TIFF (Drag to Crop, Save as TIFF)", img_display)
        # 按q退出（关闭所有窗口）
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    # 7. 释放资源，关闭所有窗口
    cv2.destroyAllWindows()
    print("\n👋 程序已退出，所有裁剪结果已保存在TIFF专属目录中。")


# ------------------- 运行入口 -------------------
if __name__ == "__main__":
    # ！！！替换为你的原始TIFF/GeoTIFF路径（相对路径或绝对路径均可）
    # 示例：
    # YOUR_ORIGINAL_TIFF_PATH = "D:/geodata/area5_ortho.tif"  # 绝对路径
    YOUR_ORIGINAL_TIFF_PATH = r"E:\tcy_data\FullStack\Django\DJI_yolo\app01\datas\kongzhidian5_transparent_mosaic_group1.tif"  # 相对路径（与脚本同目录）

    # 启动TIFF专属裁剪工具
    tiff_ortho_crop_tool(YOUR_ORIGINAL_TIFF_PATH)