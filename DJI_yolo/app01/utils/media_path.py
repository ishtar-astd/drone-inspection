"""把 URL 参数安全地解析成媒体库里的路径。"""
from pathlib import Path


def resolve_media_path(root, *parts):
    """拼接路径；任何一段包含分隔符、`..`，或结果跑到 root 之外，都抛 ValueError。"""
    for part in parts:
        if part in ('', '.', '..') or any(c in part for c in '/\\\0'):
            raise ValueError('非法路径')
    root = Path(root).resolve()
    path = root.joinpath(*parts).resolve()
    if not path.is_relative_to(root):
        raise ValueError('非法路径')
    return path
