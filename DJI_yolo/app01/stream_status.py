from DJI_yolo.local_config import setting
import threading

# 全局状态锁和状态对象
status_lock = threading.Lock()

ip_sn = "172.22.61.50"
class StreamStatus:

    def __init__(self):
        self.start_detect = False
        # 本地测试源
        # self.push_url = "rtmp://127.0.0.1:1935/live/stream"
        # 机场设备源
        # self.push_url = f"http://{ip_sn}:8080/live/{setting('SN_DOCK2_GATEWAY', '')}-165-0-7.flv"
        # 无人机设备源
        self.push_url = f"http://{ip_sn}:8080/live/{setting('SN_DOCK2_DEVICE', '')}-81-0-0.flv"
        self.is_streaming = False  # 是否正在推流/检测
        self.start_time = None      # 推流开始时间（datetime对象）
        self.end_time = None        # 推流结束时间（datetime对象）
        self.time_path = None       # 当前时间文件夹路径（如 Media/2025-06-01/12点）
        self.time_path1 = None
        self.total_stats = {        # 信息统计
            "car": 0,
            # "van": 0,
            # "bus": 0,
            # "truck": 0,
            # "total": 0,
            "illegally_car": 0,
        }
        self.last_frame_time = None # 最后收到有效帧的时间（用于断流检测）
        self.image_path = None
        self.image_li = []
        self.AI_talk = None
        self.all_dict = {}
        self.latest_detection_id = None #最新(当前)检测ID
        self.plate_li = []

    @property
    def date_folder(self):
        """获取日期文件夹名称（如 2025-06-01）"""
        if self.start_time:
            return self.start_time.strftime("%Y-%m-%d")
        return None

    @property
    def start_hour(self):
        """获取开始小时（如 12）"""
        if self.start_time:
            return self.start_time.hour
        return None

    def reset(self):
        """重置状态（用于新任务开始）"""
        self.is_streaming = False
        self.start_time = None
        self.end_time = None
        self.time_path = None
        self.time_path1 = None
        self.total_stats = {k: 0 for k in self.total_stats}
        self.last_frame_time = None

    def reset_all_dict(self):
        self.last_frame_time = None  # 最后收到有效帧的时间（用于断流检测）
        self.image_path = None
        self.image_li = []
        # self.latest_detection_id = None
        self.AI_talk = None
        self.all_dict = {}
# 全局唯一的状态实例
stream_status = StreamStatus()