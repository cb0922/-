@echo off
chcp 65001 >nul
title 比赛通知爬虫启动器
echo ==========================================
echo 正在启动比赛通知爬虫...
echo ==========================================
echo.

:: 检查Python
python --version >nul 2>&1
if errorlevel 1 (
    echo [错误] 未检测到Python，请先安装Python 3.10+
    echo 下载地址: https://www.python.org/downloads/
    pause
    exit /b 1
)

:: 启动GUI
echo 正在启动GUI界面...
python 启动爬虫.py

:: 如果失败，尝试直接启动
if errorlevel 1 (
    echo.
    echo 尝试直接启动...
    python app_gui.py
)

pause
