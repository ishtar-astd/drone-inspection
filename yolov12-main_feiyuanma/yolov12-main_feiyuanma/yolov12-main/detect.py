# -*- coding: utf-8 -*-
"""
@Auth ： 挂科边缘
@File ：detect.py
@IDE ：PyCharm
@Motto:学习新思想，争做新青年
@Email ：179958974@qq.com
"""

from ultralytics import YOLO

if __name__ == '__main__':

    # Load a model
    model = YOLO(model=r'D:\item\yolov12-main_feiyuanma\yolov12-main\runs\train\exp14\weights\best.pt')
    model.predict(source=r'D:\data\pictures\robo08',
                  save=True,
                  save_txt=True,    # ✅ 关键：生成YOLO txt标注文件！
                  save_conf=True,   # 保存置信度
                  show=False,
                  conf=0.4,        # 置信度阈值
                  )