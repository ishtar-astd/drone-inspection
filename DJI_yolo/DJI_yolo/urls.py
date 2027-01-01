"""
URL configuration for DJI_yolo project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatqterns:  path('blog/', include('blog.urls'))
"""
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import path

from DJI_yolo import settings
from app01 import views
urlpatterns = [
    path("admin/", admin.site.urls),
    path('csrf/', views.get_csrf_token, name='get_csrf_token'),
    # 推流测试
    path('push_stream/', views.push_stream, name='push_stream'),
    # 切换状态
    path('open_status/', views.open_status, name='change_status'),
    path('close_status/', views.close_status, name='change_status'),
    # 媒体库管理
    path('api4/date-folders/', views.get_date_folders, name='date-folders'),
    path('api4/time-folders/<str:date>/', views.get_time_folders, name='time-folders'),
    path('api4/files/<str:date>/<str:time_range>/<str:category>/count/', views.get_file_count, name='file-count'),
    path('api4/files/<str:date>/<str:time_range>/<str:category>/', views.get_files, name='files'),
    path('api4/preview/<str:date>/<str:time_range>/<str:category>/<str:filename>/', views.preview_file,
         name='preview-file'),
    path('api4/delete-file/<str:date>/<str:time_range>/<str:category>/<str:filename>/', views.delete_file,
         name='delete-file'),
    path('delete-file/<str:date>/<str:time_range>/<str:category>/<str:filename>', views.delete_file,
         name='delete-file'),  # 添加一个用于删除文件的 URL 路径
    path('danger_areas/', views.danger_areas, name='danger_areas'),

    # 视频流专用路由（放在其他路由后面）
    # path('stream/<str:date>/<str:time_range>/<str:category>/<str:filename>/', views.stream_video, name='stream_video'),

] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
