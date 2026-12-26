import time
from PIL import Image, ImageDraw, ImageFont
import cv2
import numpy as np


def put_chinese_text(img, text, position, font_size=24, color=(0, 255, 0)):
    font_path = "simsun.ttc"
    font = ImageFont.truetype(font_path, font_size)
    img_pil = Image.fromarray(cv2.cvtColor(img, cv2.COLOR_BGR2RGB))
    draw = ImageDraw.Draw(img_pil)
    draw.text(position, text, font=font, fill=color)
    return cv2.cvtColor(np.array(img_pil), cv2.COLOR_RGB2BGR)

# 下次任务重置


