@echo off
rem ============================================================
rem  Drone inspection platform - launcher for cmd.exe / Explorer
rem
rem  Usage:
rem      start-all.cmd          start all four services with the v2 frontend
rem      start-all.cmd stop     stop all four services
rem
rem  This is only a wrapper: it runs start-all.ps1 with the
rem  execution policy bypassed, so it works from a plain cmd
rem  window and by double-clicking in Explorer.
rem ============================================================
setlocal
set "PS1=%~dp0start-all.ps1"
set "EXTRA="
if /i "%~1"=="stop" set "EXTRA=-Stop"
if /i "%~1"=="-stop" set "EXTRA=-Stop"

if not exist "%PS1%" (
    echo [X] start-all.ps1 not found next to this file:
    echo     %PS1%
    exit /b 1
)

where powershell >nul 2>nul
if errorlevel 1 (
    echo [X] powershell.exe not found. Run the services manually instead,
    echo     see section 4 of the run guide.
    exit /b 1
)

powershell -NoProfile -ExecutionPolicy Bypass -File "%PS1%" %EXTRA%
exit /b %errorlevel%
