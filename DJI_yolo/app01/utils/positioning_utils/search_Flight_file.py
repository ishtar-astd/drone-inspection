import json


def load_data_from_json(filepath):
    """从指定路径加载 JSON 文件"""
    with open(filepath, 'r', encoding='utf-8') as file:
        return json.load(file)


def get_gps_yaw_by_frame_cnt(data, frame_cnt):
    """根据 frame_cnt 快速获取经纬度和航向角"""
    if frame_cnt < 1 or frame_cnt > len(data):
        return None, None, None
    entry = data[frame_cnt - 1]  # 因为列表索引从0开始
    return entry.get('latitude'), entry.get('longitude'), entry.get('gb_yaw')

def find_fyght_data(filepath, id):
    data = load_data_from_json(filepath)
    dic = {}
    lat, lon, yaw = get_gps_yaw_by_frame_cnt(data, id)
    dic["latitude"], dic["longitude"], dic["gb_yaw"] = lat, lon, yaw
    return dic

# 使用示例
# if __name__ == '__main__':
#     filepath = r'E:\tcy_data\FullStack\Django\DJI_yolo\app01\datas\fly.json'  # 替换为你的JSON文件路径
#     data = load_data_from_json(filepath)
#
#     frame_cnt_to_find = 2  # 假设你想找到 frame_cnt=2 的数据
#     lat, lon, yaw = get_gps_yaw_by_frame_cnt(data, frame_cnt_to_find)
#
#     print(f"Frame {frame_cnt_to_find}: Latitude={lat}, Longitude={lon}, Yaw={yaw}")