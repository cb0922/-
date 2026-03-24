@echo off
chcp 65001 >nul
echo ============================================
echo Tesseract PATH 配置工具
echo ============================================
echo.

set "TESSERACT_PATH=C:\Program Files\Tesseract-OCR"

if not exist "%TESSERACT_PATH%\tesseract.exe" (
    echo [错误] 未找到 Tesseract
echo 请确认安装路径: %TESSERACT_PATH%
    echo.
    pause
    exit /b 1
)

echo [OK] 找到 Tesseract: %TESSERACT_PATH%
echo.

:: 检查是否已在PATH中
echo %PATH% | find /i "%TESSERACT_PATH%" >nul
if %errorlevel% == 0 (
    echo [OK] Tesseract 已在 PATH 中
    echo.
    goto :verify
)

:: 添加到系统PATH
echo [*] 正在添加到系统 PATH...
setx /M PATH "%PATH%;%TESSERACT_PATH%" >nul 2>&1

if %errorlevel% == 0 (
    echo [OK] 添加成功！
) else (
    echo [错误] 添加失败，请以管理员身份运行此脚本
    echo.
    pause
    exit /b 1
)

echo.
:verify
echo ============================================
echo 验证安装
echo ============================================
echo.

:: 刷新环境变量
set "PATH=%PATH%;%TESSERACT_PATH%"

echo [*] Tesseract 版本:
"%TESSERACT_PATH%\tesseract.exe" --version

echo.
echo [*] 可用语言包:
"%TESSERACT_PATH%\tesseract.exe" --list-langs

echo.
echo ============================================
echo 配置完成！
echo ============================================
echo.
echo 请重启命令提示符或IDE使配置生效
echo.
pause
