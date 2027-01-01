# 智安慧翼 · 二维航线规划

## 本机启动

双击项目根目录的 `start-inspection.cmd`，模型预热后会打开 [二维航线规划](http://127.0.0.1:8092/#/planeRoute/editLine)。运行期间保留命令行窗口，按 Ctrl+C 结束。已有服务在运行时直接打开链接即可。

- 默认解释器为 `E:\anaconda3\envs\yolov12\python.exe`。更换电脑后可设置环境变量 `INSPECTION_PYTHON` 指向包含本项目依赖的 Python。
- 启动脚本在缺少 `inspection-dist/index.html` 时自动打包前端，需要本项目的 Node.js 和 npm 依赖。照片服务和静态页面共用本机 8092 端口，无需启动 Django、数据库或真实设备。
- 原平台 8086 端口的首页和“航线规划”菜单中也有“二维航线规划”入口，检测服务仍使用 8092 端口。
- 巡检功能已并入“二维航线规划”页。ArcGIS、Esri 卫星影像均需联网，首次加载可能需要等待。原二维和三维页面在演示模式下不连接无人机，也不下发飞行指令。
- 单独打开 `public/inspection-demo.html` 时，若本机检测服务已就绪，也会进入原平台。如果服务未启动，仅能查看旧版二维离线示例及内置图像的 40% 阈值检测记录。

## 直接导入视频

双击项目根目录的 `start-all.cmd` 可同时启动平台和本机检测服务，自动复用已启动的服务。单独使用时可双击 `start-video-inspection.cmd` 打开[视频检测](http://127.0.0.1:8092/#/planeRoute/video-inspection)。也可以从“航线规划”菜单进入“视频检测”。这个入口直接使用本机模型，不需要先画航线或连接设备。

1. 选择或拖入单个 MP4、MOV、M4V、WebM 或 AVI 视频，最大 8 GB，最长 30 分钟。也可点“使用示例视频”。推荐先试 `video/巡检视频候选/素材/B.mp4` 这类未带框原片。
2. 默认每秒按时间戳取 10 帧。可选 5 帧加快预览，或 30 帧观察快速运动。默认轨迹平均置信度下限为 40%。点击“开始检测”后可以查看进度或取消。示例视频在这里也会重新推理。
3. 点击右栏轨迹，画面会暂停在该轨迹的峰值帧。支持全屏、拖动进度条和隐藏检测框。重复经过同一屋顶可能生成多条轨迹，轨迹数不能当作建筑物数量。没有检出时可以降低阈值后重新检测。
4. 原片不会被改写。导入的文件通过回环地址交给本机服务，临时副本在请求结束时清理。切换文件或离开页面前，可用“导出 JSON”保存本次结果。每条轨迹的 `boxes` 以采样帧序号为键，对应的秒数为序号除以 `fps`。各项依次为左上角横坐标、纵坐标、宽、高和建筑检测置信度。坐标按画面宽高归一化。短暂缺失时仅插补框位置，置信度为 `null`。

视频解码依赖 FFmpeg 和同目录的 ffprobe。可用环境变量 `INSPECTION_FFMPEG` 指定 ffmpeg.exe，也会检测系统 PATH 和本机 GPTSoVits 环境。浏览器无法预览时可选“本机转码为 MP4”，使用 libopenh264 生成无声预览，长边最多 1920 像素。转码后会对预览副本检测。

检测服务使用 `POST /inspection/video?fps=10&confidence=0.4` 接收 `application/octet-stream` 视频字节，通过 NDJSON 返回进度、结果或错误。多尺度检测使用 256、288、448、512、640 和 1280 输入尺度，合并同帧重叠框。保留累计检出至少一秒、面积中位数至少占画面 0.2%、平均置信度达到所选下限的轨迹。少于一秒的片段按全段帧数检查。每次只处理一段视频。

## 视频分析与报告

1. 视频检测完成后，在“检测设置”下点击“分析并生成报告”。系统提取代表性关键帧并跳转到“数据管理与分析”。也可从原建筑巡检台账点击“视频巡检报告”查看当前标签页最近生成的报告。
2. 点击“编辑信息与备注”登记巡检人员、实际巡检日期、地点及备注。最近检测时间由系统记录。点击关键帧可放大，点击“回看”可跳回最近一段视频的对应画面。
3. 在“轨迹核查明细”点击“编辑”，保存核查状态和备注。统计与结论会随核查进度更新。模型只识别建筑，轨迹数和单帧峰值都不代表确认违建的建筑数量。
4. 点击“追加视频”，选择另一段原片，完成检测后点“合并分析并生成报告”。合并报告每段视频展示一张峰值关键帧。单帧最大值取所有视频中的最大值，检出帧占比按所有视频的检出帧总数除以分析帧总数计算。仅有插值框的帧不计入检出帧。
5. 点击“导出 Word 报告”直接下载含关键帧和核查明细的 DOCX。点击“打印 / 存为 PDF”可在系统打印窗口选择另存为 PDF。生成新报告会替换本标签页上次报告。浏览器不持久保存原片，刷新后无法回看。关闭标签页前请导出报告。

## 保存与管理航线

在二维规划页绘制完成后选择“保存航线”，填写名称并保存。历史航线管理支持导入 KML、KMZ、按名称或描述搜索、编辑、预览和下载。保存在历史记录中的规划航线是含高度的 KML 几何数据，不包含相机动作。预览页的“保存到本机”仅保存本地设置，原文件保持不变。

历史记录读写依赖本机 PostgreSQL 和 6789 服务。仅运行 8092 时可使用“文件与任务”中的“下载 KML”和“导出模拟 JSON”。需要导入历史记录时可通过根目录的 start-all.cmd 启动完整平台。

## 巡检顺序

1. 在“二维航线规划”页点右侧“绘制范围”或原地图上的多边形按钮，沿目标区域依次单击，双击最后一个顶点结束。完成后显示青色往返航线、航点数和长度。使用折线工具会保留手绘航点的顺序。
2. 在右侧参数栏设置“全局航线高度”。如需单独看片，可点“预览巡检视频”。也可提前点“选择照片”，支持多选 JPG、PNG、WebP，单张最大 32 MB、5000 万像素。
3. 点击“模拟起飞”，进入原“模拟飞行”页。相机会对准刚规划的航线，等待底图后起飞。左侧显示飞行进度，可点“暂停飞行”和“继续飞行”。选择照片时暂停计时。
4. 到达最后一个航点后，画面停在终点，弹出“模拟飞行完毕”。点“确认”才会播放 25 秒实拍片段。点击目标可暂停在该目标的峰值置信度画面，也可拖动时间轴、隐藏检测框或重新播放。
5. 视频页点“切换到照片检测”可查看已选照片，支持调整阈值、重新检测和手动框选。点“巡检视频”返回实拍片段。点“返回飞行”可回原三维场景重新起飞或回看视频，点“航线规划”可返回上次绘制的范围。手动标注仅保留在本次照片查看期间。

## 实拍片段

- 片段取自 `video/DJI_0722.MP4` 的 00:10 至 00:35，1080p、30 帧/秒，共 750 帧。原片保留。可单独播放 `video/DJI_0722_0010-0035.mp4`，或打开已带框的 `video/DJI_0722_0010-0035_review.mp4`。
- 飞行演示使用 `public/inspection-media/rooftops.mp4` 和 `src/views/planeRoute/inspection-video.json`。本地 YOLOv12 在播放前已逐帧分析，回放时按视频时间同步叠加结果。演示航线与实拍地点未做地理配准。
- 与导入视频检测共用多尺度推理流程，尺寸为 256、288、448、512、640、1280。按相邻检测框重叠度关联目标，筛选累计至少 30 帧、平均置信度不低于 40%、面积中位数不低于画面 0.2% 的目标。框位置经中值平滑，最多补齐 4 帧的位置间断，补帧不生成置信度。列表显示各目标真实检测帧的最高分。本次片段包含 5 条候选轨迹，是否属于违规建筑需人工核查。
- 需要重新分析该片段时，在项目根目录用上述环境执行 `python -B DJI_yolo/prepare_inspection_clip.py`，然后重新构建前端。

## 模型及数据边界

- `DJI_yolo/inspection_server.py` 从 `yolov12-main_feiyuanma/yolov12-main_feiyuanma/yolov12-main` 加载项目内的 Ultralytics 和 `runs/train/exp20/weights/best.pt`。照片和视频优先使用 CUDA，无可用 CUDA 设备时使用 CPU。照片输入尺寸 640，默认阈值 0.40。权重只有 `building` 一个类别，检测框显示类别和当前帧置信度（如 building 0.77），无实测分数的轨迹补帧单独标记。置信度反映模型对建筑目标的判断，违规性质需另行核查。
- `GET /inspection/health` 检查模型。向 `POST /inspection/detect` 发送照片原始字节和图片 Content-Type，`X-Inspection-Confidence` 为 0.05 至 0.99 的小数。照片经 EXIF 方向校正，仅在本机内存中处理。响应中 `findings` 的 x、y、width、height 均为相对图像宽高的比例，从左上角起算。
- 地图航线使用 WGS84 坐标，示例航点按参考画面估算，航距和飞行过程仅供演示。每张照片全图检测，照片与绘制区域没有地理配准，不能据此推算建筑地理位置。
- 可从算法目录的 `new03/valid/images` 选择 `0008.jpg` 和 `0000.jpg` 复测，当前模型在 40% 下分别返回 4 和 0 个框。这是流程检查，不代表模型准确率。

## 前端开发

在 `pilot-cloud-master-v2` 下执行。

- `npm run dev:inspection` 在 8093 端口单独调试照片与范围绘制。
- `npm run build:inspection-platform` 更新 `public/inspection-demo.html` 和包含原三维飞行组件的 `inspection-dist`。改动源码后重新构建并刷新浏览器。
- `node --test inspection-demo/planner.test.mjs inspection-demo/video-report.test.mjs` 使用 Node 24 检查航线算法和报告统计。
- `node_modules\.bin\vue-tsc.cmd -p inspection-demo/tsconfig.json --noEmit` 检查演示页类型。
- 更换模型或内置图片时，在根目录使用上述解释器执行 `python -B DJI_yolo/inspection_server.py --example` 更新离线示例记录，再构建前端。

## 示例底图

`inspection-demo/district.png` 为内置图像生成工具生成的虚构住宅区示意图。生成时使用的完整提示词如下。

```text
Use case: photorealistic-natural
Asset type: standalone high-resolution simulated orthophoto, landscape 3:2 aspect, 2400x1600, for offline testing of an urban planning map. Pure photograph, absolutely no graphics.
Primary request: A crisp finely detailed vertical straight-down satellite orthophoto of a green urban residential neighborhood on the edge of a modern city in eastern China, such as Nanchang. Full bleed top down map at zoom level 17 covering approximately 900 meters wide. Clean realistic architectural geometry and detailed grounds. The buildings are sized so you can see individual rooftop rooms. 
Composition: Most of the center is a coherent large rectangular city block with multiple parallel rows of long 6-story light stone residential apartment buildings, some warm terracotta tile roofs and many off-white flat roofs with occasional small blue tin rooftop extensions, trees and gardens in courtyards, lined up along quiet streets. The road grid is rotated slightly, long buildings angled -12 degrees, running up toward the right. A broad leafy boulevard runs from the lower left towards top left, crosswalks, tiny cars. A diagonal landscaped dark teal river bends down the far right part of frame with a single bridge, trees and park paths along river banks. Neighborhoods of diverse larger buildings, older tightly packed roofs to bottom, a small school running track and sports field near the top left edge. Real life complexity, realistic city distribution. Balanced, visually legible and sharp at all edges.
Lighting: natural bright clear midday sun, realistic building shadows to one side, saturated lush leafy deep bottle-green trees, concrete grey, muted terracotta, detailed high resolution, cool tone. Like an actual orthophotographic survey. 
No UI, no symbols, no text, no markings or labels, no drone visible, no horizon, no tilt, no haze, absolutely no clouds, no watermark.
```
