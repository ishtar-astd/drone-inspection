# visualize_danger_zones.py

import json
import os
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as MplPolygon
from app01.utils.positioning_utils.Illegal_determination import is_point_in_danger_zone_lonlat  # 导入你的判断函数

# --------------------------
# 配置
# --------------------------
DANGER_AREAS_FILE = os.environ.get(
    'DANGER_AREAS_FILE', os.path.abspath(os.path.join(os.path.join(os.path.dirname(__file__), '..', '..'), 'datas', 'danger_areas.json'))
)
OUTPUT_PNG = 'danger_zones_map.png'           # 输出图片路径
TEST_POINTS = [
    (115.826084, 28.719305),  # 区域0内
    (115.831, 28.72),         # 区域1内
    (115.84, 28.73),          # 外部
    (115.8266, 28.7189),      # 区域0内
    (115.827, 28.72),          # 外部
    (115.8255, 28.7193),          # 外部
    (115.8275, 28.7162),          # 外部
]

# --------------------------
# 主函数：可视化危险区域
# --------------------------
def visualize_danger_zones():
    # 1. 读取危险区域数据
    if not os.path.exists(DANGER_AREAS_FILE):
        print(f"❌ 文件不存在: {DANGER_AREAS_FILE}")
        return

    with open(DANGER_AREAS_FILE, 'r', encoding='utf-8') as f:
        data = json.load(f)

    # 解析多边形
    polygons = []
    for i, area in enumerate(data):
        if isinstance(area, dict) and 'path' in area:
            poly = [(float(p[0]), float(p[1])) for p in area['path'] if len(p) == 2]
            if len(poly) >= 3:
                polygons.append((i, poly))
            else:
                print(f"[警告] 区域 {i} 点数不足，跳过")
        else:
            print(f"[警告] 无效区域数据: {area}")

    if not polygons:
        print("没有有效危险区域数据可显示")
        return

    # 2. 创建图形
    fig, ax = plt.subplots(figsize=(10, 8))

    # 3. 绘制每个危险区域
    for idx, poly in polygons:
        lon_coords = [p[0] for p in poly]
        lat_coords = [p[1] for p in poly]

        # 填充多边形（半透明红色）
        polygon_patch = MplPolygon(poly, closed=True, fill=True,
                                   color='red', alpha=0.4, edgecolor='darkred', linewidth=2,
                                   label=f"危险区域 {idx}")
        ax.add_patch(polygon_patch)

        # 绘制边界
        ax.plot(lon_coords + [lon_coords[0]], lat_coords + [lat_coords[0]],
                color='darkred', linewidth=2)

        # 标注区域编号
        center_lon = sum(lon_coords) / len(lon_coords)
        center_lat = sum(lat_coords) / len(lat_coords)
        ax.text(center_lon, center_lat, f"区域{idx}",
                fontsize=12, color='white', fontweight='bold',
                ha='center', va='center', bbox=dict(boxstyle="round,pad=0.3", facecolor="red", alpha=0.8))

    # 4. 绘制测试点
    for lon, lat in TEST_POINTS:
        in_danger = is_point_in_danger_zone_lonlat(lon, lat)
        color = 'red' if in_danger else 'green'
        marker = 'x' if in_danger else 'o'
        label = "危险点" if in_danger else "安全点"

        ax.scatter(lon, lat, color=color, s=100, marker=marker, edgecolors='black', linewidth=1.2, zorder=5)
        ax.text(lon, lat + 0.0001, label, fontsize=9, ha='center', va='bottom',
                bbox=dict(boxstyle="round,pad=0.2", facecolor=color, alpha=0.8, edgecolor='black'))

    # 5. 设置图形属性
    all_lons = [p[0] for _, poly in polygons for p in poly]
    all_lats = [p[1] for _, poly in polygons for p in poly]
    padding = 0.0005  # 坐标范围外扩一点

    ax.set_xlim(min(all_lons) - padding, max(all_lons) + padding)
    ax.set_ylim(min(all_lats) - padding, max(all_lats) + padding)

    ax.set_xlabel("经度 (Longitude)", fontsize=12)
    ax.set_ylabel("纬度 (Latitude)", fontsize=12)
    ax.set_title("危险区域可视化", fontsize=14, fontweight='bold')
    ax.grid(True, linestyle='--', alpha=0.5)
    ax.set_aspect('auto')  # 地理坐标建议用 'equal'，但小范围可用 'auto'

    # 手动添加图例（避免重复）
    from matplotlib.patches import Patch
    legend_elements = [
        Patch(facecolor='red', alpha=0.4, label='危险区域'),
        plt.Line2D([0], [0], marker='o', color='w', markerfacecolor='green', markersize=10, label='安全点'),
        plt.Line2D([0], [0], marker='x', color='w', markerfacecolor='red', markersize=10, label='危险点'),
    ]
    ax.legend(handles=legend_elements, loc='upper right')

    # 6. 保存并显示
    plt.tight_layout()
    plt.savefig(OUTPUT_PNG, dpi=150, bbox_inches='tight')
    print(f"✅ 可视化地图已保存至: {OUTPUT_PNG}")

    plt.show()


# --------------------------
# 运行
# --------------------------
if __name__ == '__main__':
    visualize_danger_zones()