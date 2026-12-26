import asyncio
from channels.generic.websocket import AsyncWebsocketConsumer
from channels.layers import get_channel_layer
import json

# 缓存队列：用于保存尚未发送的数据
queue = []
# 记录是否有消费者连接
has_consumer = False

class ReportConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        global has_consumer
        # 加入指定组
        await self.channel_layer.group_add("report_group", self.channel_name)
        await self.accept()
        print("巡检报告WebSocket 已连接")
        # 设置有消费者连接的标志
        has_consumer = True
        # 尝试发送缓存数据
        await flush_queue(self.channel_layer)

    async def disconnect(self, close_code):
        global has_consumer
        # 移除组成员
        await self.channel_layer.group_discard("report_group", self.channel_name)
        print("巡检报告WebSocket 断开连接")
        # 重置消费者连接标志
        has_consumer = False

    async def receive(self, text_data=None, bytes_data=None):
        pass

    async def send_report(self, event):
        """处理 send_report 类型的消息并发送给客户端"""
        data = event['data']
        # print("【发送到客户端】", data)

        # 转换为JSON字符串发送
        try:
            # 处理可能包含的非JSON可序列化对象
            # 这里假设 image_li 包含 Path 对象，需要转换为字符串
            if 'image_li' in data:
                data['image_li'] = [str(path) for path in data['image_li']]

            await self.send(text_data=json.dumps(data))
        except Exception as e:
            print(f"【发送到客户端失败】{e}")

    @classmethod
    async def send_report_data(cls, data):
        """供其他模块调用的方法"""
        global queue, has_consumer
        # 不再检查是否有人连接，直接发送或缓存,生产模式用Redis
        channel_layer = get_channel_layer()

        # 如果没有消费者连接，将数据加入队列
        if not has_consumer:
            queue.append(data)
            for key, value in data.items():
                if key == 'image_li':
                    continue
                # print(f"{key}: {value}")
            print(f"【数据已缓存】等待消费者连接:")
        else:
            # 有消费者连接，直接发送
            await send_report(channel_layer, data)


# ========== 全局函数 ==========
# 定期检查并发送缓存数据的任务
async def queue_check_task():
    channel_layer = get_channel_layer()
    while True:
        await asyncio.sleep(1)  # 每秒检查一次
        if queue and has_consumer:
            await flush_queue(channel_layer)
# 在应用启动时启动队列检查任务
async def start_queue_check():
    asyncio.create_task(queue_check_task())
async def send_report(channel_layer, data):
    try:
        await channel_layer.group_send(
            "report_group",
            {
                "type": "send_report",
                "data": data,
            },
        )
        # print("【发送成功】", data)
    except Exception as e:
        print(f"【发送失败】{e}")


async def flush_queue(channel_layer):
    global queue
    if not queue:
        return

    items = list(queue)
    queue.clear()
    for data in items:
        await send_report(channel_layer, data)
