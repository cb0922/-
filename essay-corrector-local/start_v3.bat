@echo off
chcp 65001 >nul
title AI作文批改系统 V3

echo =========================================
echo    AI作文批改系统 V3
echo =========================================
echo.
echo 功能：单次批改 ^| 批量批改 ^| 结果查看
echo.
echo 正在启动服务器...
echo.

python server_v3.py

pause
