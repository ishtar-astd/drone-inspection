# 智安慧翼 · 无人机城市智能巡检系统

在地图上划定巡检区域、规划航线，使用视频或照片识别疑似违建，再逐条人工核查并导出报告。平台可以对接 DJI Cloud API，也可以单独运行本地视频检测。模型结果仅作为人工复核线索。

## 选择启动方式

| 目标 | 入口 | 所需资源 |
| --- | --- | --- |
| 修改地图、航线和交互界面 | `pilot-cloud-master-v2`，端口 8086 | Node.js、npm，登录和在线业务还需要后端 |
| 检测本地视频或照片 | `start-video-inspection.cmd`，端口 8092 | 前端依赖、YOLOv12 环境和自备权重 |
| 接入设备和在线巡检 | `start-all.cmd` 或 `bash start-all.sh` | 前端、两个 Java 服务、Django 和配套基础设施 |

### 前端开发

以下命令在仓库根目录的 PowerShell 中执行。建议使用 Node.js 22.18+ 或 24。

```powershell
Set-Location pilot-cloud-master-v2
npm ci
if (!(Test-Path .env.development.local)) { Copy-Item .env.example .env.development.local }
npm run dev
```

开发服务器默认监听 [127.0.0.1:8086](http://127.0.0.1:8086)。第一次启动会生成演示页。修改配置后请重启服务。地图、设备和第三方服务按需填写，留空时相应功能可能不可用。

在前端目录运行 `node --test inspection-demo/*.test.mjs` 检查航线规划和报告逻辑。运行 `npm run build:inspection-platform` 生成本地巡检页面。

### 本地视频检测

1. 在独立 Python 环境中安装 [YOLOv12 依赖](yolov12-main_feiyuanma/yolov12-main_feiyuanma/yolov12-main/requirements.txt)，按计算设备选择匹配的 PyTorch 版本。保留仓库中的自定义 ultralytics 源码。
2. 将兼容的模型放在 `yolov12-main_feiyuanma/yolov12-main_feiyuanma/yolov12-main/runs/train/exp20/weights/best.pt`。
3. 在仓库根目录设置 `$env:INSPECTION_PYTHON` 为该环境中 python.exe 的完整路径，执行 `.\start-video-inspection.cmd`，在页面选择自己的视频。

演示回放另需提供 `pilot-cloud-master-v2/public/inspection-media/rooftops.mp4`。更换资源后重新构建巡检页面。[演示说明](pilot-cloud-master-v2/inspection-demo/README.md) 中提到的本地素材不随仓库分发。

## 完整平台配置

使用 JDK 17 和各模块的 Maven Wrapper。将下表模板复制到同目录并改名，已有本地文件时请保留原件。

| 模块 | 仓库模板 | 本地文件 |
| --- | --- | --- |
| DJI 云端服务 · 8004 | [Spring Boot 配置](new-cloud-back-new/sample/src/main/resources/application.example.yml) | `application.yml` |
| GIS 服务 · 6789 | [PostGIS 配置](postgre-back-master/src/main/resources/application.example.properties) | `application.properties` |
| 检测和媒体服务 · 8005 | [Django 配置](DJI_yolo/DJI_yolo/settings.example.json) | `settings.local.json` |
| Linux 基础设施 | [容器配置](deploy-linux/.env.example) | `.env` |

1. 准备 MySQL、PostgreSQL/PostGIS、Redis、MQTT 和对象存储。可参考 [Linux 部署说明](deploy-linux/README.md)。部署前填写所有密码，使用独立低权限账户。
2. 将 [MySQL 模板](new-cloud-back-new/sql/cloud_sample.example.sql) 复制为同目录下的 `cloud_sample.sql`。替换所有 `REPLACE_` 字段后再导入新库。Web 登录名用 5–10 位，密码用 7–15 位，MQTT 账户需与代理配置一致。GIS 数据库参考 [schema.sql](postgre-back-master/sql/schema.sql)。不要向已有业务库直接导入初始化脚本。
3. 在 Java 配置中填写数据库连接、消息代理、存储和 DJI 参数。为 `jwt.secret` 单独生成强随机值，至少 32 个字符。可在本机运行 `python -c "import secrets; print(secrets.token_hex(32))"`，每个用途独立生成一次。
4. Django 的环境变量优先于本地 JSON。填写独立的 `DJANGO_SECRET_KEY`、数据库用户、密码、主机和允许访问的主机名。依赖可参考 [Conda 环境清单](environment.yml)，其中包含 Windows 平台包。按业务需要补齐模型和 `DJI_yolo/app01/datas/danger_areas.json`，或用 `DANGER_AREAS_FILE` 指定区域文件。AI 结论需要自己的讯飞星火密钥，填在 `SPARK_API_PASSWORD`。检测服务没有登录校验，默认只监听本机。确需在可信局域网使用时，设置环境变量 `DJANGO_BIND`，并在 `DJANGO_CORS_ORIGINS` 和 `DJANGO_ALLOWED_HOSTS` 中加入实际地址。
5. 核对启动脚本里的 Python 路径。Windows 运行 `start-all.cmd`，macOS/Linux 先执行 `chmod +x new-cloud-back-new/mvnw postgre-back-master/mvnw`，再执行 `bash start-all.sh`。使用自己初始化的账号登录。

## 凭据和发布范围

- 浏览器可读所有 `VITE_*` 参数。只填写允许分发的客户端参数，并在提供方限制域名、权限和配额。编号后缀用于区分原项目中不同页面的地图配置。
- 本地开发兼容旧的 MQTT 和 MinIO 直连方式。`LOCAL_*` 仅在开发服务器中注入，浏览器仍可读取。请只使用临时、低权限凭据，不要对公网开放开发服务。生产环境需接入后端授权或临时凭据服务，不能直接依赖本机直连配置。
- 业务请求使用登录会话中的令牌。可选的 DeepSeek 测试页通过本机开发服务器的 `/local-api/chat` 转发，正式部署需另配受认证的后端。不要将服务端密钥改成 `VITE_*` 变量。
- 发布前用 `git status --short --untracked-files=all` 核对文件。仅发布 Git 收录的源码，不要直接压缩整个工作目录。数据库备份、本地配置、权重、训练数据、原始视频和生成物均应留在本机。

## 第三方组件

使用和分发前请查看 [DJI Cloud API 示例许可](new-cloud-back-new/LICENSE)、[YOLOv12 许可](yolov12-main_feiyuanma/yolov12-main_feiyuanma/yolov12-main/LICENSE) 和 [SORT 许可](DJI_yolo/sort/LICENSE)。地图服务、模型、影像和设备资源还需遵守各自的授权范围。
