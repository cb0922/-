@echo off
echo ============================================
echo AI作文批改工具 - 启动服务器
echo ============================================
echo.
echo [*] 正在启动...
echo.

cd /d "%~dp0"

python app.py

echo.
echo [*] 服务器已停止
echo.
pause
