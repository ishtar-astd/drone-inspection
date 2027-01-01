# 智安慧翼 · 莱茵生命主题前端

本分支的 Web 前端默认使用莱茵生命主题。登录页和顶栏都可以切换主题，主题偏好单独保存。配色、航图和等距建筑插图由 CSS 和 SVG 绘制。

## 本地运行

独立分支只含前端源码，不包含后端、密钥和模型。准备好 Node.js 和 npm 后，在仓库根目录执行以下命令。

```sh
npm ci
npm run dev
```

默认访问 `http://127.0.0.1:8086/#/login`。构建主平台可运行 `npm run build:inspection-platform`。请根据 `.env.example` 在本地配置地图及服务，勿提交凭据、录像或构建产物。

## 服务依赖

本次提交只更新前端。登录和数据读取需配套服务，连接方式见 `vite.config.ts`。页面不提供离线账号或模拟后端。

- 8004 提供登录、工作空间和设备服务。用户、角色、审核及注册需要支持 `/manage/api/v1/access` 的新版服务。
- 6789 提供历史航线接口，包括摘要查询、单条详情及文件维护。8005 提供媒体接口。
- 本地视频分析依赖 8092 检测服务和本地模型。地图取决于相应 SDK 的网络和密钥配置。
- 上述接口和检测服务需另行部署对应版本。

## 建筑巡检

- 原有「数据管理与分析」页面显示疑似违章建筑。可导入 WGS84 GeoJSON Feature 或 FeatureCollection，支持 Point 和 Polygon。可选属性包括 category、location、confidence（0 至 1）、date（YYYY-MM-DD）和 image（HTTPS 或同源路径）。建议为每条线索提供稳定的 id 以保留复核记录。
- 「航线规划 → 绘制建筑巡检区」可划定巡检范围。报告表格中的「定位」会在原高德地图打开对应线索。
- 识别成果和人工核查记录保存在本地浏览器。配好建筑成果接口后，可在项目根目录的 .env.local 设置 VITE_GIS_RESULT_URL，支持以 GET 读取相同格式的 GeoJSON。
- VITE_BUILDING_DETECTION_WS 用于实时建筑识别画面。服务沿用 start 指令及二进制 JPEG 帧协议。现有车辆模型不可提供建筑识别结果，配置前可通过 GeoJSON 导入建筑成果。
