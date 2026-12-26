# app01/models_loader.py
import numpy as np
from .detection_engine import DetectionEngine
import logging

logger = logging.getLogger(__name__)

# 全局变量存储模型实例
_global_engine = None
_model_initialized = False
_model_warmed_up = False

def get_global_engine():
    """获取模型实例（确保已加载）"""
    global _global_engine, _model_initialized
    if not _model_initialized:
        logger.info("【模型】正在初始化 DetectionEngine...（服务启动时加载）")
        _global_engine = DetectionEngine()
        _model_initialized = True
    return _global_engine

async def warmup_models(loop, executor):
    """异步执行模型预热（首次 WebSocket 连接时调用）"""
    global _model_warmed_up
    if _model_warmed_up:
        logger.info("模型已预热，跳过重复操作")
        return

    logger.info("开始模型预热...")
    engine = get_global_engine()

    # 构造轻量图像用于预热
    vehicle_frame = np.ones((360, 640, 3), dtype=np.uint8) * 128
    # person_frame = np.ones((480, 640, 3), dtype=np.uint8) * 128

    try:
        await loop.run_in_executor(executor, engine.process_frame, vehicle_frame)
        logger.info("车辆模型预热成功")
    except Exception as e:
        logger.error(f"车辆模型预热失败: {e}")

    # try:
    #     await loop.run_in_executor(executor, engine.process_frame_person, person_frame)
    #     logger.info("人员模型预热成功")
    # except Exception as e:
    #     logger.error(f"人员模型预热失败: {e}")

    _model_warmed_up = True
    logger.info("模型预热完成")