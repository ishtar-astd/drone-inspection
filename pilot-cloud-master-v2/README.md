# 智安慧翼

## 启动 v2 前端

在 Windows 命令提示符（CMD）中执行以下命令。首次启动且尚未安装依赖时，进入项目目录后先执行 npm.cmd ci。

```cmd
cd /d "E:\drone inspection\pilot-cloud-master-v2" && npm.cmd run dev
```

等待 Vite 打印 Local 地址。项目默认使用 http://127.0.0.1:8086。

## 建筑巡检

- 原有「数据管理与分析」页面显示疑似违章建筑。可导入 WGS84 GeoJSON Feature 或 FeatureCollection，支持 Point 和 Polygon。可选属性包括 category、location、confidence（0 至 1）、date（YYYY-MM-DD）和 image（HTTPS 或同源路径）。建议为每条线索提供稳定的 id 以保留复核记录。
- 「航线规划 → 绘制建筑巡检区」可划定巡检范围。报告表格中的「定位」会在原高德地图打开对应线索。
- 识别成果和人工核查记录保存在本地浏览器。配好建筑成果接口后，可在项目根目录的 .env.local 设置 VITE_GIS_RESULT_URL，支持以 GET 读取相同格式的 GeoJSON。
- VITE_BUILDING_DETECTION_WS 用于实时建筑识别画面。服务沿用 start 指令及二进制 JPEG 帧协议。现有车辆模型不可提供建筑识别结果，配置前可通过 GeoJSON 导入建筑成果。

