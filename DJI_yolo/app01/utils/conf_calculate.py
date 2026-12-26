from collections import defaultdict

def get_most_likely_plate(records, min_conf=0.7):
    """
    输入 records: list of dict，格式如：
        {"vehicle_id": 2, "plate": "赣AP11Y0", "confidence": 0.98}
    输出: {vehicle_id: final_plate}
    """

    # Step 1: 按 vehicle_id 分组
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