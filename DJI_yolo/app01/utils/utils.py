# utils.py（新增时间处理函数）
import os
import string
from datetime import datetime
import random
from django.conf import settings

def create_date_folder(date_str):
    """创建日期文件夹"""
    date_path = os.path.join(settings.MEDIA_ROOT, date_str)
    os.makedirs(date_path, exist_ok=True)
    return date_path


def create_time_folder(date_path, start_datetime):
    """创建带时分秒的时间文件夹"""
    time_folder = start_datetime.strftime("%H时%M分%S秒")  # 格式化为 HH:MM:SS
    time_path = os.path.join(date_path, time_folder)
    os.makedirs(time_path, exist_ok=True)
    return time_path, time_folder


def rename_time_folder(time_path, start_datetime, end_datetime):
    """重命名为时间区间文件夹（HH:MM:SS-HH:MM:SS）"""
    start_str = start_datetime.strftime("%H时%M分%S秒")
    end_str = end_datetime.strftime("%H时%M分%S秒")
    new_folder = f"{start_str}-{end_str}"
    new_path = os.path.join(os.path.dirname(time_path), new_folder)

    # 处理权限问题：先尝试删除已存在的目标文件夹（谨慎操作）
    if os.path.exists(new_path):
        try:
            os.rmdir(new_path)
        except:
            pass

    try:
        os.rename(time_path, new_path)
        return new_path
    except PermissionError:
        raise PermissionError("文件夹重命名权限不足，请检查目录权限")

def random_string(length=10):
    characters = string.ascii_letters + string.digits
    return ''.join(random.choices(characters, k=length))