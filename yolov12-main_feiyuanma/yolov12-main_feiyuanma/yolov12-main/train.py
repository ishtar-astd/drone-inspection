# -*- coding: utf-8 -*-

import warnings
warnings.filterwarnings('ignore')
from ultralytics import YOLO

if __name__ == '__main__':
    model = YOLO(model=r'yolo12s.pt')

    model.train(data=r'xz.yaml',
                imgsz=960,
                epochs=80,
                batch=4,
                workers=0,
                device='0',
                optimizer='AdamW',
                #warmup_epochs=3,#预热epoch数
                #warmup_momentum=0.8,
                lr0=0.0002,
                lrf=0.01,
                mosaic=0.7,#
                close_mosaic=20,#最后20个epoch不使用mosaic，用原始图像精细微调边界
                mixup=0,
                copy_paste=0.2,#复制粘贴违建框到其他图，数据增强，专门扩充小目标
                erasing=0,
                resume=False,#从上次训练点继续训练
                project='runs/train',
                name='exp',
                single_cls=False,
                cache=False,
                patience=30,
                amp=True,
                weight_decay=0.0005#权重衰减，防止过拟合
                )