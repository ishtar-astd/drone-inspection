# -*- coding: utf-8 -*-
"""
clearempty.py
清理 xz_dataset 中没有 YOLO 标注的图片。

YOLO 数据集约定：
    images/train/xxx.jpg 的标注文件为 labels/train/xxx.txt
    images/val/xxx.jpg   的标注文件为 labels/val/xxx.txt

处理规则：
    - 若图片对应的同名 .txt 标注文件不存在，则判定该图片“没有标注”，
      将其移动到 D:\\data\\pictures\\toomuch 目录下。
    - 标注文件存在但内容为空（纯背景图）视为有效标注，不移动。
    - 同名冲突时在目标文件名后追加序号，避免覆盖。

同时扫描 train 和 val 两个子集。
"""

import shutil
from pathlib import Path

# ===================== 路径配置 =====================
# 数据集根目录（包含 images 和 labels 两个子目录）
DATASET_DIR = Path(r"D:\item\yolov12-main_feiyuanma\yolov12-main\xz_dataset")
# 无标注图片的存放目录
TRASH_DIR = Path(r"D:\data\pictures\toomuch")

# 需要检查的子集
SUBSETS = ("train", "val")
# 支持的图片后缀（小写）
IMAGE_SUFFIXES = (".jpg", ".jpeg", ".png", ".bmp")


def find_unlabeled_images(images_dir, labels_dir):
    """找出 images_dir 中没有同名 .txt 标注的图片。

    :param images_dir: 图片目录
    :type images_dir: pathlib.Path
    :param labels_dir: 对应的 YOLO 标注目录
    :type labels_dir: pathlib.Path
    :return: 无标注图片的 Path 列表
    :rtype: list[pathlib.Path]
    """
    unlabeled = []
    if not images_dir.is_dir():
        return unlabeled
    for img_path in sorted(images_dir.iterdir()):
        if not img_path.is_file():
            continue
        if img_path.suffix.lower() not in IMAGE_SUFFIXES:
            continue
        label_path = labels_dir / (img_path.stem + ".txt")
        if not label_path.is_file():
            unlabeled.append(img_path)
    return unlabeled


def unique_destination(dst_dir, name):
    """在目标目录中生成不冲突的文件路径，重名时追加 _1、_2 等序号。

    :param dst_dir: 目标目录
    :type dst_dir: pathlib.Path
    :param name: 期望的文件名
    :type name: str
    :return: 可用的目标文件完整路径
    :rtype: pathlib.Path
    """
    candidate = dst_dir / name
    if not candidate.exists():
        return candidate
    stem, suffix = candidate.stem, candidate.suffix
    index = 1
    while True:
        candidate = dst_dir / f"{stem}_{index}{suffix}"
        if not candidate.exists():
            return candidate
        index += 1


def move_unlabeled_images(unlabeled, trash_dir, subset):
    """将无标注图片移动到指定目录。

    :param unlabeled: 无标注图片路径列表
    :type unlabeled: list[pathlib.Path]
    :param trash_dir: 目标目录，不存在时自动创建
    :type trash_dir: pathlib.Path
    :param subset: 子集名称（train/val），仅用于日志输出
    :type subset: str
    :return: 成功移动的数量
    :rtype: int
    """
    trash_dir.mkdir(parents=True, exist_ok=True)
    moved = 0
    for img_path in unlabeled:
        dst_path = unique_destination(trash_dir, img_path.name)
        try:
            shutil.move(str(img_path), str(dst_path))
            moved += 1
            print(f"[{subset}] 移动: {img_path.name} -> {dst_path}")
        except OSError as exc:
            print(f"[{subset}] 移动失败: {img_path} ({exc})")
    return moved


def main():
    """扫描 train/val 子集，清理无标注图片。

    :return: 无返回值
    :rtype: None
    """
    total_moved = 0
    for subset in SUBSETS:
        images_dir = DATASET_DIR / "images" / subset
        labels_dir = DATASET_DIR / "labels" / subset
        unlabeled = find_unlabeled_images(images_dir, labels_dir)
        print(f"[{subset}] 图片目录: {images_dir}")
        print(f"[{subset}] 发现 {len(unlabeled)} 张无标注图片")
        moved = move_unlabeled_images(unlabeled, TRASH_DIR, subset)
        total_moved += moved

    print("-" * 50)
    print(f"清理完成，共移动 {total_moved} 张无标注图片到: {TRASH_DIR}")


if __name__ == "__main__":
    main()
