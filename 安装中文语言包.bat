@echo off
echo ============================================
echo Tesseract中文语言包安装工具
echo ============================================
echo.

set "TARGET_DIR=C:\Program Files\Tesseract-OCR\tessdata"
set "TARGET_FILE=%TARGET_DIR%\chi_sim.traineddata"

if not exist "%TARGET_DIR%" (
    echo [错误] Tesseract目录不存在
    echo    %TARGET_DIR%
    pause
    exit /b 1
)

echo [*] 目标: %TARGET_FILE%
echo.

if exist "%TARGET_FILE%" (
    echo [*] 删除旧文件...
    del /f "%TARGET_FILE%"
)

echo [*] 正在下载...
echo    来源: GitHub镜像
echo    大小: 约40MB
echo    这可能需要几分钟...
echo.

powershell -Command "& {$url='https://ghproxy.com/https://raw.githubusercontent.com/tesseract-ocr/tessdata/main/chi_sim.traineddata'; $output='%TARGET_FILE%'; Invoke-WebRequest -Uri $url -OutFile $output -UseBasicParsing; Write-Host 'Download complete'}"

if exist "%TARGET_FILE%" (
    for %%F in ("%TARGET_FILE%") do set FILE_SIZE=%%~zF
    echo.
    echo [OK] 下载完成!
    echo    文件: %TARGET_FILE%
    echo    大小: %FILE_SIZE% 字节
    echo.
    echo [*] 请运行 diagnose.py 验证安装
) else (
    echo.
    echo [!] 下载失败
    echo.
    echo 请尝试以下方法:
    echo.
    echo 方法1 - 使用Tesseract安装程序:
    echo    1. 打开'应用和功能'
    echo    2. 找到 Tesseract-OCR，点击'修改'
    echo    3. 展开'Language data'
    echo    4. 勾选'Chinese (Simplified)'
    echo    5. 点击 Install
    echo.
    echo 方法2 - 手动下载:
    echo    1. 用浏览器访问:
    echo       https://github.com/tesseract-ocr/tessdata
    echo    2. 点击 chi_sim.traineddata
    echo    3. 点击 Download 按钮下载
    echo    4. 复制到: %TARGET_DIR%
)

echo.
pause
