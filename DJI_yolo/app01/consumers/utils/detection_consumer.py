import base64
from asgiref.sync import sync_to_async

from app01.models import License_library
from ...models import DetectionImage
from ...services.detection_engine import logger
from collections import defaultdict

# 图像转二进制
def image_to_base64(image_path):
     with open(image_path, "rb") as img_file:
        base64_str = base64.b64encode(img_file.read()).decode("utf-8")
        return f"data:image/jpeg;base64,{base64_str}"

# 自定义胡乱方法
def correct_overcounted_stats(stats, avg_appearance=6):
    """
    简单修正严重重复统计的结果
    :param stats: 原始统计字典，如 {'car': 9918, 'van': 42, 'bus': 250, 'truck': 389, 'total': 0}
    :param avg_appearance: 每辆车平均出现在多少帧中（经验值，可调）
    :return: 修正后的统计字典
    """
    corrected = {}
    for cls in ['car', 'van', 'bus', 'truck']:
        if cls in stats:
            corrected[cls] = max(0, int(round(stats[cls] / avg_appearance)))
    # 可选：重新计算 total
    corrected['total'] = sum(corrected.values())
    corrected['illegally_car'] = int(corrected['total'] / 100)
    print(corrected)
    return corrected

# 获取车牌相关信息
@sync_to_async
def sync_license_judgement(final_plates):
    result = {}
    for vid, plate in final_plates.items():
        matched_records = License_library.objects.filter(license_plate=plate)
        if matched_records.exists():
            for record in matched_records:
                result[record.license_plate] = {
                    'name': record.name,
                    'phone': record.phone,
                    'email': record.email
                }
    return result

# 异步封装函数
async def license_judgement(final_plates):
    return await sync_license_judgement(final_plates)

# 图像存储数据库
async def save_detection_images(detection_id, image_data_list):
    print("进入数据库存储函数、。。")
    """正确使用 sync_to_async 包装同步数据库操作"""
    try:
        # 定义同步函数（注意：没有 async 关键字）
        def _save_images_sync():
            detection_images = [
                DetectionImage(
                    sid=detection_id,
                    image_data=img_data,
                )
                for img_data in image_data_list
            ]
            return DetectionImage.objects.bulk_create(detection_images)
        # 包装并调用同步函数
        await sync_to_async(_save_images_sync)()
        logger.info(f"检测图片已存入数据库，ID: {detection_id}")
        print(f"检测图片已存入数据库，ID: {detection_id}")
    except Exception as e:
        logger.error(f"图片存入数据库失败: {e}")


# 根据车牌 id 对应车牌综合计算唯一车牌
def get_most_likely_plate(records, min_conf=0.7):
    """
    输入 records: list of dict，格式如：
        {"vehicle_id": 2, "plate": "赣AP11Y0", "confidence": 0.98}
    输出: {vehicle_id: final_plate}
    """

    # 按 vehicle_id 分组
    # defaultdict 默认值字典，若访问字典内部为空，会返回相应类型，而不是报错
    grouped = defaultdict(list)
    for r in records:
        if r["confidence"] >= min_conf and len(r["plate"]) == 7:  # 只保留置信度 >= 0.7 和车牌字符长度为 7 的车牌
            grouped[r["vehicle_id"]].append(r)

    final_plates = {}

    # Step 2: 对每辆车进行加权统计
    for vid, items in grouped.items():
        score_dict = defaultdict(float)

        for item in items:
            plate = item["plate"]
            conf = item["confidence"]
            # 加权评分：直接使用置信度作为权重
            score_dict[plate] += conf

        # 选择得分最高的车牌
        if score_dict:
            best_plate = max(score_dict, key=score_dict.get)
            final_plates[vid] = best_plate

    return final_plates