@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo ============================================
echo AI作文批改工具 - 百度OCR版
echo ============================================
echo.
echo 正在启动服务器...
echo 请稍候，启动后会显示服务器状态
echo.
echo 启动成功后，请用浏览器访问: http://localhost:8080
echo.
echo ============================================
echo.
python run_baidu.py
echo.
echo 服务器已停止
echo 按任意键退出...
pause >nul
