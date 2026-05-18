@echo off
echo ============================================
echo AI作文批改工具 - 启动服务器
echo ============================================
echo.
echo [*] 正在检查环境...
echo.

cd /d "%~dp0"

echo [*] 当前目录: %cd%
echo.

echo [*] 检查Python...
python --version 2>nul
if errorlevel 1 (
    echo [错误] 未找到Python，尝试使用py命令...
    py --version 2>nul
    if errorlevel 1 (
        echo [错误] Python未安装！
        pause
        exit /b 1
    )
    set PYTHON_CMD=py
) else (
    set PYTHON_CMD=python
)

echo.
echo [*] Python版本检查完成
echo.
echo [*] 正在启动Web服务器...
echo [*] 请稍候...
echo.

%PYTHON_CMD% web_server.py

echo.
echo [*] 服务器已停止
echo.
pause
