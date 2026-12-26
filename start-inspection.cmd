@echo off
setlocal
cd /d "%~dp0"
set "PAGE=inspection-demo"
set "MODE="
if /I "%~1"=="video" (
  set "PAGE=video-inspection"
  set "MODE=--video"
)
curl.exe -fsS --max-time 2 --noproxy "*" http://127.0.0.1:8092/inspection/health 2>nul | findstr /I "YOLOv12" >nul
if not errorlevel 1 (
  start "" "http://127.0.0.1:8092/#/planeRoute/%PAGE%"
  exit /b 0
)
if not defined INSPECTION_PYTHON set "INSPECTION_PYTHON=E:\anaconda3\envs\yolov12\python.exe"
if not exist "%INSPECTION_PYTHON%" (
  echo Set INSPECTION_PYTHON to the path of python.exe in your YOLOv12 environment.
  pause
  exit /b 1
)
if not exist "pilot-cloud-master-v2\inspection-dist\index.html" (
  pushd "pilot-cloud-master-v2"
  call npm.cmd run build:inspection-platform
  if errorlevel 1 (
    popd
    pause
    exit /b 1
  )
  popd
)
echo Loading YOLOv12. Keep this window open to use the demo.
"%INSPECTION_PYTHON%" -B "DJI_yolo\inspection_server.py" --open %MODE%
if errorlevel 1 pause
