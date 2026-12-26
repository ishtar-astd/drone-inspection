import re
import json

def srt_to_json(srt_file_path, output_json_path):
    """
    将大疆生成的 SRT 文件转换为精简的 JSON 文件。
    支持多行数据内容（如 GPS 信息在后续行）
    """
    # 正则表达式
    block_index_pattern = r'^\d+$'
    time_line_pattern = r'(\d{2}:\d{2}:\d{2},\d{3})\s+-->\s+(\d{2}:\d{2}:\d{2},\d{3})'
    frame_cnt_pattern = r'FrameCnt:\s*(\d+)'
    lat_pattern = r'\[latitude:\s*([+-]?\d+\.\d+)'
    lon_pattern = r'\[longitude:\s*([+-]?\d+\.\d+)'
    gb_yaw_pattern = r'\[gb_yaw:\s*([+-]?\d+\.\d+)'

    result = []

    with open(srt_file_path, 'r', encoding='utf-8') as file:
        lines = [line.strip() for line in file if line.strip()]

    i = 0
    while i < len(lines):
        # 1. 读取 block index
        if re.match(block_index_pattern, lines[i]):
            block_index = int(lines[i])
            i += 1
            if i >= len(lines): break

            # 2. 读取时间行
            time_match = re.match(time_line_pattern, lines[i])
            if not time_match:
                i += 1
                continue
            start_time_str = time_match.group(1)
            h, m, s_ms = start_time_str.split(":")
            s, ms = s_ms.split(",")
            timestamp_srt = round(int(h) * 3600 + int(m) * 60 + int(s) + int(ms)/1000, 3)
            i += 1
            if i >= len(lines): break

            # 3. 读取 FrameCnt
            frame_cnt_match = re.search(frame_cnt_pattern, lines[i])
            frame_cnt = int(frame_cnt_match.group(1)) if frame_cnt_match else None
            i += 1
            if i >= len(lines): break

            # 4. 向后查找包含 latitude / longitude / gb_yaw 的数据行（可能跨行）
            data_line = ""
            lines_in_block = []
            # 最多向后读取 5 行（防止无限循环）
            for j in range(5):
                if i + j >= len(lines):
                    break
                line = lines[i + j]
                lines_in_block.append(line)
                data_line += " " + line
                # 如果已经包含关键字段，提前停止
                if 'latitude' in line and 'longitude' in line and 'gb_yaw' in line:
                    break
            i += len(lines_in_block)  # 跳过已读的行

            # 5. 提取数据
            lat_match = re.search(lat_pattern, data_line)
            lon_match = re.search(lon_pattern, data_line)
            gb_yaw_match = re.search(gb_yaw_pattern, data_line)

            latitude = float(lat_match.group(1)) if lat_match else None
            longitude = float(lon_match.group(1)) if lon_match else None
            gb_yaw = float(gb_yaw_match.group(1)) if gb_yaw_match else None

            entry = {
                "block_index": block_index,
                "frame_cnt": frame_cnt,
                "timestamp_srt": timestamp_srt,
                "latitude": latitude,
                "longitude": longitude,
                "gb_yaw": gb_yaw
            }
            result.append(entry)
        else:
            i += 1

    # 写出 JSON
    with open(output_json_path, 'w', encoding='utf-8') as f:
        json.dump(result, f, indent=2, ensure_ascii=False)

    print(f"✅ 转换完成！共 {len(result)} 个帧，已保存至 {output_json_path}")
srt_to_json(r"E:\tcy_data\FullStack\Django\DJI_yolo\app01\datas\10sDJI.SRT", r"fly.json")