# views.py
import re
import time
from datetime import datetime
from pathlib import Path
from django.middleware.csrf import get_token
import os
import subprocess
import threading
from django.http import FileResponse, JsonResponse
from django.urls import reverse
from django.conf import settings
import asyncio
import json
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods

from .consumers.detection_consumer import DetectionStreamConsumer
from .models import DetectionImage
from .utils.media_path import resolve_media_path
from .utils.utils import create_date_folder, create_time_folder
from .stream_status import stream_status

# MEDIA_ROOT = Path(settings.MEDIA_ROOT)
MEDIA_ROOT_PATH = Path(settings.MEDIA_FILE)
def read_stderr(process):
    for line in iter(process.stderr.readline, b''):
        print("FFmpeg STDERR:", line.strip().decode('utf-8', errors='ignore'))


def get_csrf_token(request):
    token = get_token(request)
    print(token)
    return JsonResponse({'csrfToken': token})

def open_status(request):
    """
    开始推流，执行巡检逻辑
    """
    print("调用 open_status，准备启动检测...")

    # ------------------- 1. 创建日期文件夹 -------------------
    start_datetime = datetime.now()
    date_str = start_datetime.strftime('%Y-%m-%d')
    date_path = create_date_folder(date_str)

    # ------------------- 2. 创建时间文件夹（如 15:30:45）-------------------
    time_path, time_folder = create_time_folder(date_path, start_datetime)

    # ------------------- 3. 创建三类子文件夹 -------------------
    original_path = os.path.join(time_path, '原视频')
    recognized_path = os.path.join(time_path, '识别视频')
    image_path = os.path.join(time_path, '关键帧图片')

    for folder in [original_path, recognized_path, image_path]:
        os.makedirs(folder, exist_ok=True)

    # ------------------- 4. 更新全局状态 -------------------
    stream_status.start_time = start_datetime
    stream_status.time_path = time_path          # 注意：统一命名，避免 time_path1
    stream_status.original_path = original_path
    stream_status.recognized_path = recognized_path
    stream_status.image_path = image_path
    stream_status.start_datetime = start_datetime

    # ------------------- 5. 标记状态：开始检测 -------------------
    stream_status.start_detect = True
    print(f"【open_status】已设置 start_detect=True")
    print(f"视频流地址: {stream_status.push_url}")
    print(f"关键帧保存路径: {stream_status.image_path}")

    # ------------------- 6. 启动检测后台线程 -------------------
    # 避免重复启动
    if not hasattr(stream_status, 'detection_running') or not stream_status.detection_running:
        # stream_status.detection_running = True
        detection_thread = threading.Thread(
            target=run_detection_in_background,
            daemon=True  # 主程序退出时自动结束
        )
        detection_thread.start()
        print("【检测线程】已启动")
    else:
        print("【检测线程】已在运行中")

    return JsonResponse({
        'status': 'success',
        'message': '检测已启动，正在拉流...',
        'push_url': stream_status.push_url,
        'save_path': time_path
    })

def close_status(request):
    stream_status.start_detect = False
    print("close_status，状态切换为True")
    print("状态切换为False")
    return JsonResponse({'status':200})


def push_stream(request):
    print("前端返回本地视频，准备推流")
    video_file = request.FILES.get('video')
    if not video_file:
        return JsonResponse({'error': '未上传视频文件'}, status=400)

    # ------------------- 创建精确时间文件夹 -------------------
    start_datetime = datetime.now()  # 记录精确到秒的开始时间

    date_str = start_datetime.strftime('%Y-%m-%d')
    date_path = create_date_folder(date_str)
    stream_status.start_time = datetime.now()
    # 创建带时分秒的文件夹（如 15:30:45）
    time_path1, time_folder = create_time_folder(date_path, start_datetime)

    # 创建三类子文件夹
    original_path = os.path.join(time_path1, '原视频')
    recognized_path = os.path.join(time_path1, '识别视频')
    image_path = os.path.join(time_path1, '关键帧图片')
    stream_status.image_path = image_path  # 保存到全局状态
    for folder in [original_path, recognized_path, image_path]:
        os.makedirs(folder, exist_ok=True)

    stream_status.time_path1 = time_path1

    # ------------------- 保存上传视频 -------------------
    original_video_name = f"original_{start_datetime.strftime('%H%M%S')}.mp4"
    original_video_path = os.path.join(original_path, original_video_name)
    with open(original_video_path, 'wb') as f:
        for chunk in video_file.chunks():
            f.write(chunk)

    # ------------------- 推流配置 -------------------

    recognized_video_name = f"recognized_{start_datetime.strftime('%H%M%S')}.mp4"
    recognized_video_path = os.path.join(recognized_path, recognized_video_name)

    command = [
        "ffmpeg",
        "-re",
        "-i", original_video_path,
        "-c:v", "libx264",
        "-preset", "ultrafast",
        "-tune", "zerolatency",
        "-g", "50",
        "-r", "30",
        "-vf", "scale=1280:720",
        "-an",
        "-f", "flv",
        stream_status.push_url,
        "-f", "mp4",
        recognized_video_path
    ]

    try:
        process = subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE)

        # 启动日志线程
        threading.Thread(target=read_stderr, args=(process,), daemon=True).start()

        time.sleep(2)  # 给点时间初始化
        if process.poll() is not None:
            stderr_output = process.stderr.read().decode('utf-8')
            print(f"FFmpeg 启动失败: {stderr_output}")
            return JsonResponse({'error': 'FFmpeg 推流启动失败'}, status=500)

        stream_status.is_streaming = True
        stream_status.start_detect = True

        print("start_detect变成true")
        detection_thread = threading.Thread(
            target=run_detection_in_background,
            daemon=True
        )
        detection_thread.start()

        return JsonResponse({
            'status': 'success',
        })
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)

def run_detection_in_background():
    try:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        loop.run_until_complete(DetectionStreamConsumer().start_detection())
    except Exception as e:
        print(f"后台检测线程异常: {e}")

def get_date_folders(request):
    page = int(request.GET.get('page', 1))
    page_size = int(request.GET.get('page_size', 10))

    if not MEDIA_ROOT_PATH.is_dir():
        return JsonResponse({'data': [], 'total': 0})
    date_folders = []
    for name in os.listdir(MEDIA_ROOT_PATH):
        folder_path = MEDIA_ROOT_PATH / name
        if folder_path.is_dir() and len(name.split('-')) == 3:
            date_folders.append({'date': name})

    date_folders.sort(key=lambda x: x['date'], reverse=True)
    start = (page - 1) * page_size
    end = start + page_size
    return JsonResponse({
        'data': date_folders[start:end],
        'total': len(date_folders)
    })

def get_time_folders(request, date):
    try:
        date_path = resolve_media_path(MEDIA_ROOT_PATH, date)
    except ValueError:
        return JsonResponse({'error': '非法路径'}, status=400)
    if not date_path.is_dir():
        return JsonResponse({'error': '日期文件夹不存在'}, status=404)

    page = int(request.GET.get('page', 1))
    page_size = int(request.GET.get('page_size', 10))
    time_folders = []

    for name in os.listdir(date_path):
        time_path = date_path / name
        if time_path.is_dir():
            original_count = len(os.listdir(time_path / '原视频')) if (time_path / '原视频').is_dir() else 0
            recognized_count = len(os.listdir(time_path / '识别视频')) if (time_path / '识别视频').is_dir() else 0
            image_count = len(os.listdir(time_path / '关键帧图片')) if (time_path / '关键帧图片').is_dir() else 0

            time_folders.append({
                'time_range': name,  # 直接使用时间区间名称
                'original_count': original_count,
                'recognized_count': recognized_count,
                'image_count': image_count
            })

    time_folders.sort(key=lambda x: x['time_range'], reverse=True)
    start = (page - 1) * page_size
    end = start + page_size
    return JsonResponse({
        'data': time_folders[start:end],
        'total': len(time_folders)
    })

def get_file_count(request, date, time_range, category):
    try:
        category_path = resolve_media_path(MEDIA_ROOT_PATH, date, time_range, category)
    except ValueError:
        return JsonResponse({'error': '非法路径'}, status=400)
    if not category_path.is_dir():
        return JsonResponse({'count': 0})

    count = len(os.listdir(category_path))
    return JsonResponse({'count': count})

def get_files(request, date, time_range, category):
    try:
        category_path = resolve_media_path(MEDIA_ROOT_PATH, date, time_range, category)

        if not category_path.is_dir():
            return JsonResponse({'error': '文件类别不存在'}, status=404)

        page = int(request.GET.get('page', 1))
        page_size = int(request.GET.get('page_size', 10))
        files = []

        for filename in sorted(os.listdir(category_path)):
            file_path = category_path / filename
            if file_path.is_file():
                link = reverse('preview-file', args=[date, time_range, category, filename])
                files.append({'name': filename, 'url': request.build_absolute_uri(link)})

        start = (page - 1) * page_size
        end = start + page_size
        return JsonResponse({
            'data': files[start:end],
            'total': len(files),
            'status': 'success'
        })
    except ValueError:
        return JsonResponse({'error': '非法路径或分页参数'}, status=400)
    except Exception as e:
        print(f"文件列表错误: {str(e)}")
        return JsonResponse({
            'error': '服务器内部错误',
            'detail': str(e)
        }, status=500)

# 默认关闭 DEBUG，媒体预览不能依赖 Django 的开发静态文件路由。
@require_http_methods(["GET", "HEAD"])
def preview_file(request, date, time_range, category, filename):
    try:
        path = resolve_media_path(MEDIA_ROOT_PATH, date, time_range, category, filename)
        if not path.is_file():
            return JsonResponse({'error': '文件不存在'}, status=404)
        media_types = {
            '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.png': 'image/png',
            '.webp': 'image/webp', '.mp4': 'video/mp4', '.mov': 'video/quicktime',
            '.webm': 'video/webm', '.avi': 'video/x-msvideo',
        }
        content_type = media_types.get(path.suffix.lower())
        if not content_type:
            return JsonResponse({'error': '不支持预览此类文件'}, status=415)
        response = FileResponse(path.open('rb'), content_type=content_type)
        response['Cache-Control'] = 'private, no-store'
        return response
    except ValueError:
        return JsonResponse({'error': '非法路径'}, status=400)
    except OSError:
        return JsonResponse({'error': '文件不可用'}, status=404)


@require_http_methods(["DELETE"])
def delete_file(request, date, time_range, category, filename):
    try:
        file_path = resolve_media_path(MEDIA_ROOT_PATH, date, time_range, category, filename)
        if not file_path.is_file():
            return JsonResponse({'error': '文件不存在'}, status=404)

        os.remove(file_path)
        return JsonResponse({'status': 'success'})
    except ValueError:
        return JsonResponse({'error': '非法路径'}, status=400)
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)

# 获取数据库中的关键帧图片
def test(request):
    """获取最新的检测图片"""
    print("进入test视图函数")
    print("latest_detection_id：", stream_status.latest_detection_id)
    try:
        # 从stream_status获取最新检测ID
        latest_id = stream_status.latest_detection_id
        latest_id = re.sub(r'[^a-zA-Z0-9]', '', latest_id)
        print("正则匹配后:", latest_id)
        if not latest_id:
            return JsonResponse({"error": "没有找到最新的检测记录"}, status=404)

        # 获取该检测记录下的所有图片
        images = DetectionImage.objects.filter(sid=latest_id)

        if not images:
            return JsonResponse({"error": "未找到相关图片"}, status=404)

        # 构建响应数据
        image_data = []
        for img in images:
            image_data.append({
                "id": str(img.id),
                "data": img.image_data,
            })

        return JsonResponse({
            "status": "success",
            "data": image_data
        })

    except Exception as e:
        return JsonResponse({"error": str(e)}, status=500)


def get_keyframe_images(requests):

    return JsonResponse({"msg": "没问题"})


# 定义存储文件路径
DANGER_AREAS_FILE = os.environ.get(
    'DANGER_AREAS_FILE', os.path.abspath(os.path.join(os.path.dirname(__file__), 'datas', 'danger_areas.json'))
)
os.makedirs(os.path.dirname(DANGER_AREAS_FILE), exist_ok=True)
# @csrf_exempt
@require_http_methods(["POST"])
def danger_areas(request):
    try:
        # 解析请求体 JSON 数据
        data = json.loads(request.body)

        # 提取危险区域列表
        danger_areas_data = data.get('danger_areas', [])

        if not isinstance(danger_areas_data, list):
            return JsonResponse(
                {"error": "Invalid data format: 'danger_areas' should be a list"},
                status=400
            )

        # 将数据写入本地文件（覆盖模式）
        with open(DANGER_AREAS_FILE, 'w', encoding='utf-8') as f:
            json.dump(danger_areas_data, f, ensure_ascii=False, indent=4)

        print(f"危险区域数据已保存至 {DANGER_AREAS_FILE}")  # 可选：打印日志

        return JsonResponse({
            "msg": "没问题",
            "received_count": len(danger_areas_data)
        }, status=200)

    except json.JSONDecodeError:
        return JsonResponse({"error": "Invalid JSON format"}, status=400)
    except Exception as e:
        return JsonResponse({"error": f"服务器内部错误: {str(e)}"}, status=500)

# 修复无法播放视频的bug（后期修改）
# views.py 末尾添加

# import os
# from django.http import Http404, HttpResponse
# from django.conf import settings
# from django.utils.http import http_date
# ffmpeg -re -i "C:\Users\wyk31\Desktop\11-1.mp4" -c:v libx264 -preset ultrafast -tune zerolatency -g 50 -r 30 -vf scale=1280:720 -an -f flv rtmp://127.0.0.1:1935/live/stream
# def stream_video(request, date, time_range, category, filename):
#     """
#     支持 Range 请求的视频流视图（仅用于 .mp4）
#     """
#     # 构建文件路径
#     file_path = os.path.join(settings.MEDIA_ROOT, date, time_range, category, filename)
#
#     if not os.path.exists(file_path):
#         raise Http404("视频文件不存在")
#
#     # 只允许 .mp4
#     if not filename.lower().endswith('.mp4'):
#         raise Http404("仅支持 .mp4 视频")
#
#     file_size = os.path.getsize(file_path)
#     content_type = 'video/mp4'
#
#     # 获取 Range 头
#     range_header = request.META.get('HTTP_RANGE', None)
#     if range_header:
#         try:
#             # 解析 Range: bytes=0-1023
#             range_ = range_header.split('=')[1]
#             start, end = range_.split('-')
#             start = int(start)
#             end = int(end) if end else file_size - 1
#             length = end - start + 1
#
#             with open(file_path, 'rb') as f:
#                 f.seek(start)
#                 data = f.read(length)
#
#             response = HttpResponse(
#                 data,
#                 content_type=content_type,
#                 status=206  # Partial Content
#             )
#             response['Content-Range'] = f'bytes {start}-{end}/{file_size}'
#             response['Accept-Ranges'] = 'bytes'
#             response['Content-Length'] = str(length)
#             response['Last-Modified'] = http_date(os.path.getmtime(file_path))
#             return response
#         except Exception as e:
#             # 如果解析失败，降级为完整返回
#             pass
#
#     # 没有 Range 请求，完整返回
#     with open(file_path, 'rb') as f:
#         data = f.read()
#
#     response = HttpResponse(data, content_type=content_type)
#     response['Content-Length'] = str(file_size)
#     response['Last-Modified'] = http_date(os.path.getmtime(file_path))
#     return response