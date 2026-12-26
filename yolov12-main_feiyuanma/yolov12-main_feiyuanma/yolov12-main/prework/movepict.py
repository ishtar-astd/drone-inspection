# -*- coding: utf-8 -*-
"""
movepict.py
从源目录中随机抽取 20% 的 jpg 图片，再将抽中的图片按 8:2 的比例
分别移动（或复制）到 train 目录和 val 目录。

划分逻辑（以共 576 张图片为例）：
    1. 从全部图片中随机抽取 20%（约 115 张）；
    2. 抽中的图片里 80%（约 92 张）放入 train 目录；
    3. 抽中的图片里 20%（约 23 张）放入 val 目录。

使用固定随机种子保证划分结果可复现。
"""

import random
import shutil
from pathlib import Path

# ===================== 路径配置 =====================
# 图片源目录
SOURCE_DIR = Path(r"D:\data\pictures\robo08")
# 训练集图片目标目录
TRAIN_DIR = Path(
    r"D:\data\pictures\alldata\image\train"
)
# 验证集图片目标目录
VAL_DIR = Path(
    r"D:\data\pictures\alldata\image\val"
)

# ===================== 比例配置 =====================
EXTRACT_RATIO = 0.8  # 从源目录抽取的图片占全部图片的比例
TRAIN_RATIO = 0.80    # 抽中的图片中放入 train 目录的比例
RANDOM_SEED = 42      # 随机种子，修改后会得到不同的随机划分

# 文件操作方式：
#   "move" —— 移动图片（源目录中的图片会被移走）
#   "copy" —— 复制图片（保留源目录中的原始图片）
OPERATION = "move"


def collect_images(source_dir):
    """收集源目录下所有 jpg/jpeg 格式的图片（不递归子目录）。

    :param source_dir: 图片源目录
    :type source_dir: pathlib.Path
    :return: 源目录中全部 jpg/jpeg 图片的 Path 列表
    :rtype: list[pathlib.Path]
    :raises FileNotFoundError: 源目录不存在时抛出
    """
    if not source_dir.is_dir():
        raise FileNotFoundError(f"源目录不存在: {source_dir}")

    # 同时兼容 .jpg/.JPG/.jpeg/.JPEG 等大小写后缀
    images = [
        p for p in source_dir.iterdir()
        if p.is_file() and p.suffix.lower() in (".jpg", ".jpeg")
    ]
    images.sort()  # 先按文件名排序，保证随机抽样的输入稳定
    return images


def split_images(images, extract_ratio, train_ratio, seed):
    """随机抽取指定比例的图片，并将抽中的图片划分为训练集和验证集。

    :param images: 全部候选图片路径列表
    :type images: list[pathlib.Path]
    :param extract_ratio: 抽取比例（0~1），如 0.20 表示抽取 20%
    :type extract_ratio: float
    :param train_ratio: 抽中图片中训练集所占比例（0~1），如 0.80
    :type train_ratio: float
    :param seed: 随机种子，相同种子产生相同的划分结果
    :type seed: int
    :return: (训练集图片列表, 验证集图片列表)
    :rtype: tuple[list[pathlib.Path], list[pathlib.Path]]
    :raises ValueError: 图片为空或比例不在 (0, 1] 范围内时抛出
    """
    if not images:
        raise ValueError("源目录中没有找到 jpg/jpeg 图片")
    if not (0 < extract_ratio <= 1):
        raise ValueError("extract_ratio 必须在 (0, 1] 范围内")
    if not (0 < train_ratio <= 1):
        raise ValueError("train_ratio 必须在 (0, 1] 范围内")

    rng = random.Random(seed)

    # 第一步：从全部图片中无放回地随机抽取 20%
    extract_count = round(len(images) * extract_ratio)
    extract_count = max(1, min(extract_count, len(images)))
    selected = rng.sample(images, extract_count)

    # 第二步：打乱抽中的图片，再按 8:2 切分
    rng.shuffle(selected)
    train_count = round(len(selected) * train_ratio)
    train_count = max(1, min(train_count, len(selected)))

    train_images = selected[:train_count]
    val_images = selected[train_count:]
    return train_images, val_images


def transfer_images(images, dst_dir, operation):
    """将图片移动或复制到目标目录，目标已存在同名文件时跳过。

    :param images: 待处理的图片路径列表
    :type images: list[pathlib.Path]
    :param dst_dir: 目标目录，不存在时会自动创建
    :type dst_dir: pathlib.Path
    :param operation: 操作方式，"move" 表示移动，"copy" 表示复制
    :type operation: str
    :return: (成功处理数量, 跳过数量)
    :rtype: tuple[int, int]
    :raises ValueError: operation 不是 "move"/"copy" 时抛出
    """
    if operation not in ("move", "copy"):
        raise ValueError('operation 只能是 "move" 或 "copy"')

    dst_dir.mkdir(parents=True, exist_ok=True)
    success_count = 0
    skip_count = 0

    for src_path in images:
        dst_path = dst_dir / src_path.name
        if dst_path.exists():
            # 目标位置已有同名文件，跳过以免覆盖已有数据
            print(f"[跳过] 目标已存在同名文件: {dst_path}")
            skip_count += 1
            continue
        if operation == "move":
            shutil.move(str(src_path), str(dst_path))
        else:
            shutil.copy2(str(src_path), str(dst_path))
        success_count += 1

    return success_count, skip_count


def main():
    """执行“随机抽取 20% + 8:2 划分到 train/val”的完整流程。

    :return: 无返回值
    :rtype: None
    """
    print(f"源目录: {SOURCE_DIR}")
    images = collect_images(SOURCE_DIR)
    print(f"共找到 {len(images)} 张 jpg/jpeg 图片")

    train_images, val_images = split_images(
        images, EXTRACT_RATIO, TRAIN_RATIO, RANDOM_SEED
    )
    print(
        f"随机抽取 {len(train_images) + len(val_images)} 张 "
        f"({EXTRACT_RATIO:.0%})，其中 train {len(train_images)} 张，"
        f"val {len(val_images)} 张"
    )
    print(f"操作方式: {OPERATION}")

    train_ok, train_skip = transfer_images(train_images, TRAIN_DIR, OPERATION)
    val_ok, val_skip = transfer_images(val_images, VAL_DIR, OPERATION)

    print("-" * 50)
    print(f"train 目录: {TRAIN_DIR}")
    print(f"  成功 {train_ok} 张，跳过 {train_skip} 张")
    print(f"val 目录: {VAL_DIR}")
    print(f"  成功 {val_ok} 张，跳过 {val_skip} 张")
    print("处理完成")


if __name__ == "__main__":
    main()
