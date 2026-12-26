import json

def find(block_id):
    # 步骤1: 读取 JSON 文件
    with open(r"E:\tcy_data\FullStack\Django\DJI_yolo\app01\datas\50\tiles_index.json", 'r', encoding='utf-8') as f:
        data_list = json.load(f)  # 返回的是一个列表
    dict = {}
    # 步骤2: 遍历列表，找到对应 block_id 的项
    def find_block_by_id(data_list, block_id):
        for item in data_list:
            if item.get("block_id") == block_id:
                return item
        return None  # 没找到返回 None

    # 查找
    block_data = find_block_by_id(data_list, block_id)

    # 步骤3: 如果找到了，提取你需要的字段
    if block_data:
        # print("找到匹配的数据：")
        dict["width"] = block_data['width_px']
        dict["heigh"] = block_data['height_px']
        dict["resolution_x"] = block_data['bbox'][0]
        dict["resolution_y"] = block_data['bbox'][1]
        return dict
    else:
        print(f"未找到 block_id = {block_id} 的数据")

# resp = find(20)
# print(resp)