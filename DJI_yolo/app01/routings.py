from django.urls import re_path
from app01.consumers import detection_consumer, report_consumer

websocket_urlpatterns = [
    re_path(r'^ws/detection/$', detection_consumer.DetectionStreamConsumer.as_asgi()),
    re_path(r'^ws/report/$', report_consumer.ReportConsumer.as_asgi()),
]