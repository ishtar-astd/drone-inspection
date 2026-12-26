import torch
import numpy as np
import cv2
from torch.autograd import Variable
from .LPRNet import build_lprnet
from scipy.stats import hmean
from pathlib import Path


# 获取当前文件所在目录
current_dir = Path(__file__).resolve().parent

# 使用相对路径构造完整路径
LPRNet_path = current_dir.parent / "models" / "Final_LPRNet_model_1.pth"

CHARS = ['京', '沪', '津', '渝', '冀', '晋', '蒙', '辽', '吉', '黑',
         '苏', '浙', '皖', '闽', '赣', '鲁', '豫', '鄂', '湘', '粤',
         '桂', '琼', '川', '贵', '云', '藏', '陕', '甘', '青', '宁',
         '新',
         '0', '1', '2', '3', '4', '5', '6', '7', '8', '9',
         'A', 'B', 'C', 'D', 'E', 'F', 'G', 'H', 'J', 'K',
         'L', 'M', 'N', 'P', 'Q', 'R', 'S', 'T', 'U', 'V',
         'W', 'X', 'Y', 'Z', 'I', 'O', '-'
         ]

class LPRNetRecognizer:
    def __init__(self, model_path: str = LPRNet_path):
        self.char_set = CHARS
        self.device = torch.device('cpu')  # 强制使用 CPU
        self.lprnet = self._init_model(model_path)
        self.img_size = (94, 24)  # WxH

    def _init_model(self, model_path: str) -> torch.nn.Module:
        """完整模型初始化"""
        model = build_lprnet(
            lpr_max_len=8,
            phase=False,
            class_num=len(self.char_set)
        )
        state_dict = torch.load(model_path, map_location=self.device)
        model.load_state_dict(state_dict)
        model.to(self.device)
        model.eval()
        print(f"Model loaded on {self.device}")
        return model

    def preprocess(self, image: np.ndarray) -> torch.Tensor:
        """完整预处理流程"""
        # 调整尺寸
        if image.shape[:2] != self.img_size[::-1]:
            image = cv2.resize(image, self.img_size)

        # 归一化
        image = image.astype('float32')
        image -= 127.5
        image *= 0.0078125  # 1/128

        # 转换维度 (H,W,C) -> (C,H,W) -> (1,C,H,W)
        image = np.transpose(image, (2, 0, 1))
        image = torch.from_numpy(image).unsqueeze(0)
        return Variable(image.to(self.device))

    def _calculate_geo_mean(self, confidences: list) -> float:
        """计算几何平均置信度"""
        if not confidences:
            return 0.0
        product = 1.0
        for c in confidences:
            product *= c
        return product ** (1.0 / len(confidences))

    def decode_predictions(self, preds: np.ndarray) -> tuple:
        """
        CTC greedy decoder with:
        - Softmax normalization
        - Repeat character collapse only if not separated by blank
        - Overall confidence aggregation
        """
        # preds shape: [num_classes, time_steps]
        probs = torch.nn.functional.softmax(torch.from_numpy(preds), dim=0).numpy()

        char_indices = []
        confidences = []

        blank_index = len(self.char_set) - 1  # 假设最后一个是 blank 类

        prev_idx = None
        for t in range(probs.shape[1]):
            idx = np.argmax(probs[:, t])
            conf = probs[idx, t]

            # 跳过空白
            if idx == blank_index:
                prev_idx = idx
                continue

            # 跳过重复：只有当当前等于上一个且上一个不是 blank 才跳过
            if idx == prev_idx:
                continue

            char_indices.append(idx)
            confidences.append(conf)
            prev_idx = idx

        final_chars = [self.char_set[i] for i in char_indices]

        # 计算平均置信度(调和平均计算方式)
        if confidences and all(c > 0 for c in confidences):
            avg_conf = float(hmean(confidences))
        else:
            avg_conf = 0.0
        return "".join(final_chars), avg_conf

        return "".join(final_chars), avg_conf

    def recognize(self, plate_image: np.ndarray) -> tuple:
        """完整识别流程"""
        # 预处理
        input_tensor = self.preprocess(plate_image)

        # 前向推理
        with torch.no_grad():
            preds = self.lprnet(input_tensor).cpu().numpy()[0]  # (68, 18)

        # 解码结果
        plate_str, confs = self.decode_predictions(preds)

        return plate_str, confs

    @staticmethod
    def visualize_result(image: np.ndarray, plate_bbox: tuple, result: str, confidence: float) -> np.ndarray:
        """完整可视化方法"""
        x1, y1, x2, y2 = plate_bbox
        # 绘制车牌框
        cv2.rectangle(image, (x1, y1), (x2, y2), (0, 255, 0), 2)
        # 显示识别结果和置信度
        text = f"{result} ({confidence:.1%})"
        cv2.putText(image, text, (x1, y1-10),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)
        return image