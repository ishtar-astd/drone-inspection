from django.db import models

class DetectionImage(models.Model):
    """
    存储检测过程中的关键帧图片
    """
    sid = models.CharField(max_length=36)
    image_data = models.TextField(verbose_name="图片数据(Base64)")

    class Meta:
        db_table = 'keyframe_image'  # 指定数据库表名

class License_library(models.Model):
    """
    整个小区录入的车辆信息
    """

    sid = models.CharField(max_length=36)
    license_plate = models.CharField(max_length=16, verbose_name="车牌号")
    name = models.CharField(max_length=16, verbose_name="姓名")
    phone = models.CharField(max_length=11, verbose_name="手机号")
    email = models.CharField(max_length=32, verbose_name="邮箱")

    class Meta:
        db_table = 'license_library'  # 指定数据库表名