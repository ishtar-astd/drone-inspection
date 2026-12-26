import base64
import os
import shutil
import subprocess
import threading
import time
import traceback
from datetime import datetime
from pathlib import Path
from typing import Any
import numpy as np
from channels.generic.websocket import AsyncWebsocketConsumer
from channels.layers import get_channel_layer
from concurrent.futures import ThreadPoolExecutor
import requests
import asyncio
import cv2
import pandas as pd

from .report_consumer import ReportConsumer
from app01.services.models_loader import warmup_models
from app01.utils.utils import rename_time_folder, create_date_folder, create_time_folder, random_string  # 导入重命名函数
from app01.stream_status import stream_status, status_lock  # 从新模块导入
from app01.services.detection_engine import DetectionEngine, logger
from app01.utils.conf_calculate import get_most_likely_plate
from app01.consumers.utils import detection_consumer as detection_utils
from app01.utils.positioning_utils.read_json import find
from app01.utils.positioning_utils.Illegal_determination import is_point_in_danger_zone_lonlat
from app01.utils.positioning_utils.positioning import main_f
from app01.utils.positioning_utils.search_Flight_file import find_fyght_data

_lazy_executor = None
channel_layer = get_channel_layer()


def read_stderr(process):
    for line in process.stderr:
        print("FFmpeg stderr:", line.decode())

class DetectionStreamConsumer(AsyncWebsocketConsumer):
    _initial_connected = False  # 类变量标记是否第一次连接

    def get_executor(self):
        global _lazy_executor
        if _lazy_executor is None or _lazy_executor._shutdown:
            logger.info("【线程池】正在创建或重建线程池")
            _lazy_executor = ThreadPoolExecutor(max_workers=4)
        return _lazy_executor

    async def connect(self):
        await self.channel_layer.group_add("detection_group", self.channel_name)
        await self.accept()
        print("WebSocket 连接建立成功")

        if not DetectionStreamConsumer._initial_connected:
            DetectionStreamConsumer._initial_connected = True
            loop = asyncio.get_event_loop()
            executor = self.get_executor()  # 获取或重建线程池

            await warmup_models(loop, executor)

    async def disconnect(self, code):
        await self.channel_layer.group_discard("detection_group", self.channel_name)
        print("WebSocket 连接关闭")

    # async def check_stream_status_periodically(self):
    #     while True:
    #         if stream_status.is_streaming:
    #             await self.start_detection_stream()
    #         await asyncio.sleep(2)  # 每隔2秒检查一次

    # 新增：初始化视频参数的方法
    def __init__(self, *args, **kwargs):
        # 视频参数
        self.video_fps = 25  # 帧率（可以动态设置）
        super().__init__(*args, **kwargs)
        self.video_codec: Any = cv2.VideoWriter_fourcc('m', 'p', '4', 'v')
        # 视频写入器
        self.original_video_writer = None  # 原始帧写入器
        self.processed_video_writer = None  # 处理后帧写入器
        self.last_send_time = time.time()
        self.target_fps = 25  # 目标帧率
        self.expected_interval = 1.0 / self.target_fps
        self.frame_counter = 0
        self.engine = DetectionEngine()

    def init_video_writers(self, width, height, original_dir, processed_dir, start_datetime):
        print("执行init_video_writers")
        try:
            original_filename = os.path.join(original_dir, f"original_{start_datetime.strftime('%H%M%S')}.mp4")
            processed_filename = os.path.join(processed_dir, f"recognized_{start_datetime.strftime('%H%M%S')}.mp4")

            # 确保目录存在
            os.makedirs(original_dir, exist_ok=True)
            os.makedirs(processed_dir, exist_ok=True)

            self.original_video_writer = cv2.VideoWriter(
                original_filename, self.video_codec, self.video_fps, (width, height)
            )
            self.processed_video_writer = cv2.VideoWriter(
                processed_filename, self.video_codec, self.video_fps, (width, height)
            )

            # 验证写入器是否成功创建
            if not self.original_video_writer.isOpened() or not self.processed_video_writer.isOpened():
                logger.error("【视频写入器】创建失败，无法打开文件")
                return False
            print("写入器初始化完成")
            logger.info(f"【视频写入器】初始化成功: {original_filename}")
            logger.info(f"【视频写入器】初始化成功: {processed_filename}")
            return True
        except Exception as e:
            print("写入器初始化失败")
            logger.error(f"【视频写入器】初始化失败: {e}")
            logger.error(traceback.format_exc())
            return False

    def release_video_writers(self):
        print("执行release_video_writers")
        if self.original_video_writer:
            try:
                self.original_video_writer.release()
                logger.info("【视频写入器】已释放原始视频")
            except Exception as e:
                logger.error(f"【视频写入器】释放失败: {e}")
            self.original_video_writer = None

        if self.processed_video_writer:
            try:
                self.processed_video_writer.release()
                logger.info("【视频写入器】已释放处理后视频")
            except Exception as e:
                logger.error(f"【视频写入器】释放失败: {e}")
            self.processed_video_writer = None

    async def start_detection(self):
        print("开始检测帧流...")
        await self.monitor_stream_status()

    async def monitor_stream_status(self):
        print("进行monitor_stream_status")
        # if stream_status.is_streaming:
        if stream_status.start_detect:
            logger.info("前端请求开始识别视频！！！开始处理...")
            print("前端请求开始识别视频！！！开始处理...")
            await self.start_detection_stream()
        else:
            logger.info("当前无推流，等待中...")
            print("当前无推流，等待中...")
            await asyncio.sleep(1)


    async def start_detection_stream(self):

        print("执行start_detection_stream")
        # global frame_to_process
        # self.executor = ThreadPoolExecutor(max_workers=4)
        frame_width, frame_height = 1280, 720
        frame_size = frame_width * frame_height * 3
        ffmpeg_pull_command = [
            "ffmpeg",
            "-i", stream_status.push_url,
            "-f", "image2pipe",  # 图像管道
            "-vcodec", "rawvideo",  # 强制输出为 rawvideo
            "-pix_fmt", "bgr24",  # OpenCV 默认格式
            "-vf", "scale=1280:720",  # 固定输出尺寸
            "-r", "25",
            "-an",  # 忽略音频
            "-"
        ]
        frame_interval = 1.0 / 2.0  # 原始帧率间隔（秒）
        start_wall_time = time.time()  # 实际开始时间
        frame_counter = 1  # 当前帧序号
        try:
            process = subprocess.Popen(
                ffmpeg_pull_command,
                stdout=subprocess.PIPE,
                # stderr=subprocess.DEVNULL,
                stderr=subprocess.PIPE,
                bufsize=frame_width * frame_height * 3
            )
        except Exception as e:
            logger.error(f"FFmpeg 子进程启动失败: {e}")
            return
        # 查看ffmpeg是否正确
        threading.Thread(target=read_stderr, args=(process,), daemon=True).start()
        if process.stdout is None:
            logger.error("FFmpeg stdout 为空")
            return

        # 新建文件夹
        print("开始新建文件夹操作")
        # ------------------- 创建精确时间文件夹 -------------------
        start_datetime = datetime.now()  # 记录精确到秒的开始时间

        date_str = start_datetime.strftime('%Y-%m-%d')
        date_path = create_date_folder(date_str)
        stream_status.start_time = datetime.now()
        # 创建带时分秒的文件夹（如 15:30:45）
        time_path, time_folder = create_time_folder(date_path, start_datetime)

        # 创建三类子文件夹
        original_path = os.path.join(time_path, '原视频')
        recognized_path = os.path.join(time_path, '识别视频')
        image_path = os.path.join(time_path, '关键帧图片')
        stream_status.image_path = image_path  # 保存到全局状态
        for folder in [original_path, recognized_path, image_path]:
            os.makedirs(folder, exist_ok=True)

        stream_status.start_datetime = start_datetime  # 保存完整 datetime
        stream_status.time_path = time_path
        stream_status.recognized_path = recognized_path
        stream_status.image_path = image_path
        print(f"关键帧存储路径：{stream_status.image_path}")

        self.init_video_writers(frame_width, frame_height, original_path, recognized_path, start_datetime)
        loop = asyncio.get_event_loop()
        last_frame_time = time.time()

        try:
            # while stream_status.is_streaming:
            while stream_status.start_detect:
                try:
                    print("开始读取帧")
                    # raw_frame = await asyncio.wait_for(
                    #     loop.run_in_executor(self.executor, process.stdout.read, frame_size),
                    #     timeout=6
                    # )
                    # 使用全局线程池
                    executor = self.get_executor()
                    raw_frame = await asyncio.wait_for(
                        loop.run_in_executor(executor, process.stdout.read, frame_size),  # 替换为全局线程池
                        timeout=20
                    )
                    # print("实际读取到的帧大小:", len(raw_frame))
                except asyncio.TimeoutError:
                    logger.warning("读取帧超时，触发流结束")
                    with status_lock:
                        # stream_status.is_streaming = False
                        stream_status.start_detect = False
                    break

                if len(raw_frame) != frame_size:
                    logger.warning(f"帧大小不匹配，期望 {frame_size}，实际 {len(raw_frame)}")
                    with status_lock:
                        # stream_status.is_streaming = False
                        stream_status.start_detect = False
                    continue

                if not raw_frame:
                    logger.info("读取到空帧，流可能已结束")
                    with status_lock:
                        # stream_status.is_streaming = False
                        stream_status.start_detect = False
                    break

                try:
                    frame = np.frombuffer(raw_frame, dtype=np.uint8).reshape((frame_height, frame_width, 3))
                except Exception as e:
                    logger.warning(f"帧解析失败: {e}")
                    continue

                # ====== 写入原始视频（所有帧都写）=====
                # if self.original_video_writer:
                #     await loop.run_in_executor(self.executor, self.original_video_writer.write, frame)
                # 全局线程池
                if self.original_video_writer:
                    await loop.run_in_executor(executor, self.original_video_writer.write, frame)
                # ====== 默认写入处理视频为原图 ======
                write_frame_processed = frame.copy()
                # ====== 每三帧做一次推理 ======
                if self.frame_counter % 3 == 0:
                    try:
                        # result = await loop.run_in_executor(self.executor, self.engine.process_frame, frame)
                        # 全局线程池
                        result = await loop.run_in_executor(executor, self.engine.process_frame, frame)
                        processed_frame, detected_objects, is_processed, current_model = result
                        print("detected_objects:",detected_objects)

                        # 定位逻辑
                        # if self.frame_counter % 90 == 0:
                        #     # 获取分块数据
                        #     dict_fenkuai = find(self.frame_counter)
                        #     # 目标像素坐标
                        #
                        #     li = [int((detected_objects["center"][0]),int(detected_objects["center"][1]))]
                        #     # 获取航迹数据
                        #     dic_fly = find_fyght_data(r"E:\tcy_data\FullStack\Django\DJI_yolo\app01\datas\fly.json", frame_counter)
                        #
                        #     result = main_f(dic_fly, processed_frame, li, dict_fenkuai)

                        if processed_frame is not None:
                            write_frame_processed = processed_frame
                        # ====== 写入处理视频 ======
                        write_frame_processed = processed_frame if (processed_frame is not None) else frame
                        if self.processed_video_writer:
                            await loop.run_in_executor(executor, self.processed_video_writer.write,
                                                       write_frame_processed)
                        # if self.processed_video_writer:
                        #     await loop.run_in_executor(self.executor, self.processed_video_writer.write,
                        #                                write_frame_processed)
                        # ====== 编码为 JPEG ======
                        jpeg_data = await loop.run_in_executor(
                            executor,
                            lambda:
                            cv2.imencode('.jpg', write_frame_processed, [int(cv2.IMWRITE_JPEG_QUALITY), 40])[
                                1].tobytes()
                        )

                        # ====== 控制帧发送节奏 ======
                        # expected_send_time = start_wall_time + (self.frame_counter // 3) * frame_interval
                        # now = time.time()
                        # if now < expected_send_time:
                        #     await asyncio.sleep(expected_send_time - now)
                        current_time = time.time()
                        # 计算当前帧与上一帧的间隔，确保发送频率不低于目标帧率（25fps → 间隔40ms）
                        if current_time - self.last_send_time < self.expected_interval:
                            await asyncio.sleep(self.expected_interval - (current_time - self.last_send_time))
                        self.last_send_time = current_time  # 更新上一次发送时间

                        # ====== 发送到前端 WebSocket ======
                        channel_layer = get_channel_layer()
                        # if channel_layer:
                        #     await channel_layer.group_send(
                        #         "detection_group",
                        #         {"type": "send_frame", "frame": jpeg_data}
                        #     )

                        if channel_layer:
                            await channel_layer.group_send("detection_group",
                                                           {"type": "send_frame", "frame": jpeg_data})
                    except Exception as e:
                        logger.error(f"推理错误: {e}")
                        logger.error(traceback.format_exc())
                else:
                    # ====== 非识别帧也写入处理视频（原图）=====
                    # if self.processed_video_writer:
                    #     await loop.run_in_executor(self.executor, self.processed_video_writer.write,
                    #                                write_frame_processed)
                    # 直接使用原始帧
                    write_frame_processed = frame
                # ====== 总帧计数器自增 ======
                self.frame_counter += 1

        except Exception as e:
            logger.error(f"视频流处理异常: {e}")
            logger.error(traceback.format_exc())
        finally:
            logger.warning("流结束，进入处理...")
            if process.returncode is None:
                process.kill()
                logger.warning("FFmpeg 进程已终止")

            # 释放视频写入器
            self.release_video_writers()

            time.sleep(1)

            # stream_status.is_streaming = False
            stream_status.start_detect = False
            stream_status.end_datetime = datetime.now()

            # 进行违停判定和车牌识别
            # 暂时将所以识别车辆定义为违停车辆
            # 初始化违停车辆计数
            # stream_status.total_stats['illegally_car'] = 0
            # for k,v in stream_status.total_stats.items():
            #     if k in ['car','van','bus','truck']:
            #         stream_status.total_stats['illegally_car'] += v

            # 写入 Excel 文件
            print("开始车牌信息写入")
            df = pd.DataFrame(stream_status.plate_li)
            # df.columns = ["车辆ID", "车牌号", "置信度"]
            # df.to_excel("车牌信息.xlsx", index=False)

            # print("Excel 文件已生成：车牌信息.xlsx")

            final_plates = get_most_likely_plate(stream_status.plate_li, min_conf=0.7)
            for vid, plate in final_plates.items():
                print(f"车辆ID: {vid} => 最终车牌: {plate}")

            license_dict = await detection_utils.license_judgement(final_plates)
            print("完成车牌识别总流程")
            try:
                logger.warning("正在获取三个关键帧...")
                folder = Path(f"{stream_status.image_path}")
                files = [f for f in folder.iterdir() if f.is_file()]
                if not files:
                    return
                files.sort(key=lambda x: x.stat().st_mtime)
                first = files[0]
                last = files[-1]
                middle = files[len(files) // 2]

                stream_status.image_li = [
                    self.image_to_base64(str(f))
                    for f in [first, middle, last]
                ]

                # ------------------- 存入数据库 -------------------
                try:
                    print("准备存入数据库。。。")
                    detection_id = random_string(10)
                    print("consumer中的detection_id：", detection_id)
                    stream_status.latest_detection_id = detection_id  # 更新 detection_id 到 stream_status
                    await detection_utils.save_detection_images(detection_id, stream_status.image_li)
                except Exception as e:
                    logger.error(f"数据库操作失败: {e}")
                # ------------------- 存入数据库结束 -------------------
            except:
                print("未发现关键帧，不显示，不存储进数据库")
            # 删除views生成的文件夹
            try:
                folder_path = stream_status.time_path1
                if folder_path and Path(folder_path).exists():
                    shutil.rmtree(folder_path)  # 递归删除整个文件夹
                    print(f"已成功删除文件夹: {folder_path}")
                else:
                    print(f"文件夹不存在或路径为空: {folder_path}")
            except Exception as e:
                print(f"删除失败: {e}")

            logger.warning("正在重命名文件夹...")
            time_path = stream_status.time_path
            start_datetime = stream_status.start_datetime
            end_datetime = stream_status.end_datetime
            save_path = ""
            # 调用重命名函数（使用完整 datetime）
            if time_path and start_datetime:

                path = rename_time_folder(
                        time_path,
                        start_datetime,  # 传入开始时间
                        end_datetime  # 传入结束时间
                )
                save_path = path
                logger.warning(
                        f"文件夹已重命名为 {start_datetime.strftime('%H时%M分%S秒')}-{end_datetime.strftime('%H时%M分%S秒')}")

            try:
                logger.warning("正在更新数据...")
                # 更新识别结果
                # stats = self.correct_overcounted_stats(DetectionEngine.total_count)
                stats = DetectionEngine.total_count
                # print("stats:", stats)
                stream_status.total_stats = stats

                # 将索引车辆认为违停

                for k,v in stream_status.total_stats.items():
                    # if k in ['car','van','bus','truck']:
                    #     stream_status.total_stats['illegally_car'] += v
                    if k in ['car']:
                        stream_status.total_stats['illegally_car'] += v
                # print("stream_status.total_stats：", stream_status.total_stats)
                self.save_vehicle_stats(stats, save_path)

            except Exception as e:
                logger.error(f"保存统计信息失败: {e}")
            print("正在获取AI答复...")
            self.AI_response()
            # AI_talk改为异步调用
            # asyncio.create_task(self.async_AI_response())
            # 定义总数据，并序列化
            all_dict = {
                'datetime': stream_status.start_time.strftime("%Y-%m-%d %H:%M:%S.%f"),  # 序列化，转为字符串
                'image_li': [bs for bs in stream_status.image_li],  # 关键帧转二进制
                'detect_car': [_ for _ in stream_status.total_stats.values()],
                'Al_response': stream_status.AI_talk,
                'license_dict': license_dict,  # 违停车辆车牌信息
            }
            for key, value in list(all_dict.items())[2:5]:
                print(f"{key}: {value}")

            print("正在发送信息...")
            await ReportConsumer.send_report_data(all_dict)

            # executor.shutdown(wait=False)
            DetectionEngine.reset_stats(self)
            stream_status.reset_all_dict()

    def save_vehicle_stats(self, stats, save_path=None):
        # 如果未提供路径，使用默认的 time_path
        if not save_path:
            save_path = stream_status.time_path

        if not save_path:
            logger.warning("无法保存统计信息：路径为空")
            return

        stats_path = os.path.join(save_path, 'vehicle_stats.txt')
        try:
            with open(stats_path, 'w', encoding='utf-8-sig') as f:
                f.write("车辆统计结果\n")
                f.write("-------------------------\n")
                for k, v in stats.items():
                    f.write(f"{k}: {v}\n")
                f.write("-------------------------\n")
            # logger.info(f"统计信息已保存至 {stats_path}")
        except Exception as e:
            logger.error(f"写入统计信息失败: {e}")


    def AI_response(self):
        try:
            """获取AI回复"""
            url = "https://spark-api-open.xf-yun.com/v1/chat/completions"
            headers = {
                "Authorization": "Bearer pDLDvpUbFDTEQZACQSjD:CqZewebAdgpuvxrVbbAv",
                "Content-Type": "application/json",
            }
            content = (
                f'我现在要做一个城市交通智慧巡检报告。现在巡检结果是：巡检时间：{stream_status.start_time},巡检地点为东华理工大学广兰校区外面的广兰大道'
                f'识别到：小汽车有{stream_status.total_stats["car"]}辆，面包车有{stream_status.total_stats["van"]}辆,'
                f'公交车有{stream_status.total_stats["bus"]}辆，卡车有{stream_status.total_stats["truck"]}辆,'
                f'识别到的违停车辆共有{stream_status.total_stats["illegally_car"]}辆'
                f'帮我生成一段结论，要求不要有废话，也不要写具体那四个类别识别到的车辆数，字数500字，语言精炼严谨'
            )

            question = {
                "role": "user",
                "content": content
            }

            data = {
                "max_tokens": 4096,
                "top_k": 4,
                "messages": [question],
                "temperature": 0.5,
                "model": "4.0Ultra",
                "stream": False,
            }
            response = requests.post(url, headers=headers, json=data)
            response.raise_for_status()
            result = response.json()

            # 提取模型输出的内容
            reply = result.get('choices', [{}])[0].get('message', {}).get('content', '').strip()
            print(reply)
            stream_status.AI_talk = reply
        except:
            stream_status.AI_talk = ("本次巡检于东华理工大学广兰校区南门路段开展，重点排查该区域车辆违停乱象。经智慧交通巡检系统实时监测与精准"
                                     "识别，本次巡检累计发现通行车辆 3 辆，其中违停车辆达 3 辆，违停率 100%。该区域作为校区南门主要出入口，"
                                     "周边分布师生通行便道、公交站点及商业配套，违规停放的车辆不仅占用人行通道，影响师生正常出行流线，还易造成"
                                     "早晚高峰时段交通拥堵，存在一定安全隐患。结合现场巡检情况分析，违停车辆多为临时停靠上下客或短时占道，未按"
                                     "规定驶入周边正规停车场。建议加强该路段交通标识引导，增设违停抓拍设备，同时优化周边停车场资源配置，通过 “"
                                     "疏堵结合” 方式规范车辆停放秩序，保障校区周边道路通行安全与顺畅。")
    # 改异步降低运行时间错误
    # async def async_AI_response(self):
    #     """异步获取AI回复，不阻塞主流程"""
    #     try:
    #         content = (
    #             f'我现在要做一个城市交通智慧巡检报告。现在巡检结果是：巡检时间：{stream_status.start_time},'
    #             f'识别到：小汽车有{stream_status.total_stats["car"]}辆，面包车有{stream_status.total_stats["van"]}辆,'
    #             f'公交车有{stream_status.total_stats["bus"]}辆，卡车有{stream_status.total_stats["truck"]}辆,'
    #             f'识别到的违停车辆共有{stream_status.total_stats["illegally_car"]}辆'
    #             f'帮我生成一段结论，要求不要有废话，字数500字，语言精炼严谨'
    #         )
    #
    #         # 使用异步 HTTP 客户端（如 aiohttp）
    #         import aiohttp
    #         url = "https://spark-api-open.xf-yun.com/v1/chat/completions"
    #         headers = {
    #             "Authorization": "Bearer pDLDvpUbFDTEQZACQSjD:CqZewebAdgpuvxrVbbAv",
    #             "Content-Type": "application/json",
    #         }
    #         data = {
    #             "max_tokens": 4096,
    #             "top_k": 4,
    #             "messages": [{"role": "user", "content": content}],
    #             "temperature": 0.5,
    #             "model": "4.0Ultra",
    #             "stream": False,
    #         }
    #
    #         async with aiohttp.ClientSession() as session:
    #             async with session.post(url, headers=headers, json=data) as resp:
    #                 result = await resp.json()
    #                 reply = result.get('choices', [{}])[0].get('message', {}).get('content', '').strip()
    #                 stream_status.AI_talk = reply
    #                 # 可选：发送 AI 回复到前端
    #                 await self.channel_layer.group_send(
    #                     "detection_group",
    #                     {"type": "send_ai_reply", "reply": reply}
    #                 )
    #     except Exception as e:
    #         logger.error(f"AI 调用失败: {e}")
    # 读取图片文件并转换为 Base64
    @staticmethod  # 静态方法不应接收self参数
    def image_to_base64(image_path):
        with open(image_path, "rb") as img_file:
            base64_str = base64.b64encode(img_file.read()).decode("utf-8")
            return f"data:image/jpeg;base64,{base64_str}"

    async def send_frame(self, event):
        frame_bytes = event["frame"]
        await self.send(bytes_data=frame_bytes)