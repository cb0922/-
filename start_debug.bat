@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo ============================================
echo 调试版服务器 - 强制使用百度OCR
echo ============================================
echo.
python debug_server.py
echo.
echo 服务器已停止
pause
