import onnxruntime as ort
import cv2
import numpy as np
import logging

logger = logging.getLogger(__name__)


# 加载ONNX模型
def load_onnx_model(model_path, providers=None):
    """加载ONNX模型并创建推理会话"""
    try:
        # 设置默认提供者
        if providers is None:
            providers = ['CPUExecutionProvider']

        # 创建会话选项
        session_options = ort.SessionOptions()
        session_options.graph_optimization_level = ort.GraphOptimizationLevel.ORT_ENABLE_ALL
        session_options.enable_cpu_mem_arena = True
        session_options.enable_mem_pattern = True

        # 加载模型
        session = ort.InferenceSession(
            model_path,
            session_options=session_options,
            providers=providers
        )

        logger.info(f"成功加载ONNX模型: {model_path}")
        return session
    except Exception as e:
        logger.error(f"加载ONNX模型失败: {e}")
        raise


def run_onnx_inference(onnx_session, input_image, input_shape=(384, 640), normalize=True):
    """使用ONNX模型进行推理"""
    try:
        # 记录开始时间
        start_time = cv2.getTickCount()

        # 获取模型输入信息
        input_info = onnx_session.get_inputs()[0]
        input_name = input_info.name
        input_dtype = input_info.type

        # 图像预处理
        img = preprocess_image(input_image, input_shape, input_dtype, normalize)

        # 执行推理
        output_names = [output.name for output in onnx_session.get_outputs()]
        outputs = onnx_session.run(output_names, {input_name: img})

        # 计算推理时间
        inference_time = (cv2.getTickCount() - start_time) / cv2.getTickFrequency() * 1000
        logger.debug(f"ONNX推理耗时: {inference_time:.2f}ms")

        return outputs
    except Exception as e:
        logger.error(f"ONNX推理失败: {e}")
        raise


def preprocess_image(image, input_shape, input_dtype, normalize=True):
    """图像预处理函数"""
    try:
        # 调整图像大小
        img = cv2.resize(image, (input_shape[1], input_shape[0]))

        # 数据类型转换
        if input_dtype == 'tensor(float)':
            img = img.astype(np.float32)
        elif input_dtype == 'tensor(double)':
            img = img.astype(np.float64)
        else:
            logger.warning(f"不支持的输入数据类型: {input_dtype}，使用float32")
            img = img.astype(np.float32)

        # 归一化处理
        if normalize:
            img /= 255.0

            # 标准化（使用ImageNet均值和标准差）
            mean = np.array([0.485, 0.456, 0.406], dtype=np.float32)
            std = np.array([0.229, 0.224, 0.225], dtype=np.float32)
            img = (img - mean) / std

        # 维度转换: HWC -> CHW -> NCHW
        img = np.transpose(img, (2, 0, 1))  # HWC -> CHW
        img = np.expand_dims(img, axis=0)  # CHW -> NCHW

        return img
    except Exception as e:
        logger.error(f"图像预处理失败: {e}")
        raise