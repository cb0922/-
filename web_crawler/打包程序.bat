@echo off
chcp 65001 >nul
title 比赛通知爬虫 - 打包工具
echo ==========================================
echo 比赛通知爬虫 - 打包成EXE工具
echo ==========================================
echo.

:: 检查Python
python --version >nul 2>&1
if errorlevel 1 (
    echo [错误] 未检测到Python，请先安装Python 3.10+
    pause
    exit /b 1
)

echo [1/4] 正在安装打包依赖...
pip install pyinstaller PyQt6 -q
if errorlevel 1 (
    echo [错误] 依赖安装失败
    pause
    exit /b 1
)

echo [2/4] 正在清理旧文件...
if exist build rmdir /s /q build
if exist dist rmdir /s /q dist

echo [3/4] 正在打包程序...
python build_exe.py --portable
if errorlevel 1 (
    echo [错误] 打包失败
    pause
    exit /b 1
)

echo [4/4] 打包完成！
echo.
echo ==========================================
echo 输出文件：
echo   dist/比赛通知爬虫.exe
echo   dist/比赛通知爬虫_便携版/
echo ==========================================
echo.
pause
