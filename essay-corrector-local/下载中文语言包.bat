@echo off
echo ============================================
echo Tesseract中文语言包下载工具
echo ============================================
echo.

set "TARGET_DIR=C:\Program Files\Tesseract-OCR\tessdata"
set "TARGET_FILE=%TARGET_DIR%\chi_sim.traineddata"

if exist "%TARGET_FILE%" (
    echo [OK] 中文语言包已存在！
    echo    %TARGET_FILE%
    pause
    exit /b 0
)

if not exist "%TARGET_DIR%" (
    echo [错误] Tesseract目录不存在
    echo    %TARGET_DIR%
    pause
    exit /b 1
)

echo [*] 目标: %TARGET_FILE%
echo [*] 大小: 约40MB
echo.

echo [*] 正在下载...
echo    来源: GitHub
echo.

powershell -Command "& {Invoke-WebRequest -Uri 'https://github.com/tesseract-ocr/tessdata/raw/main/chi_sim.traineddata' -OutFile '%TARGET_FILE%' -UseBasicParsing}"

if exist "%TARGET_FILE%" (
    echo.
    echo [OK] 下载完成！
    echo    %TARGET_FILE%
    echo.
    echo [*] 请运行 diagnose.py 验证安装
) else (
    echo.
    echo [!] 下载失败
    echo.
    echo 请手动下载:
    echo    https://github.com/tesseract-ocr/tessdata/raw/main/chi_sim.traineddata
    echo 复制到:
    echo    %TARGET_DIR%
)

echo.
pause
