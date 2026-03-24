# Tesseract-OCR Windows 自动安装脚本
# 以管理员身份运行 PowerShell 执行此脚本

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Tesseract-OCR 安装程序" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# 设置安装路径
$installPath = "C:\Program Files\Tesseract-OCR"
$downloadUrl = "https://digi.bib.uni-mannheim.de/tesseract/tesseract-ocr-w64-setup-5.3.3.20231005.exe"
$installerPath = "$env:TEMP\tesseract-installer.exe"

# 检查是否已安装
if (Test-Path "$installPath\tesseract.exe") {
    Write-Host "[OK] Tesseract-OCR 已安装在: $installPath" -ForegroundColor Green
    
    # 添加到PATH
    $currentPath = [Environment]::GetEnvironmentVariable("Path", "Machine")
    if (-not $currentPath.Contains($installPath)) {
        Write-Host "[*] 添加到系统PATH..." -ForegroundColor Yellow
        [Environment]::SetEnvironmentVariable("Path", "$currentPath;$installPath", "Machine")
        Write-Host "[OK] PATH已更新，请重启终端" -ForegroundColor Green
    }
    
    # 测试
    Write-Host ""
    Write-Host "测试Tesseract..." -ForegroundColor Cyan
    & "$installPath\tesseract.exe" --version
    
    Write-Host ""
    Write-Host "========================================" -ForegroundColor Green
    Write-Host "Tesseract-OCR 安装完成！" -ForegroundColor Green
    Write-Host "========================================" -ForegroundColor Green
    exit 0
}

Write-Host "[*] 正在下载 Tesseract-OCR..." -ForegroundColor Yellow
Write-Host "[*] 下载地址: $downloadUrl" -ForegroundColor Gray

try {
    # 下载安装程序
    Invoke-WebRequest -Uri $downloadUrl -OutFile $installerPath -UseBasicParsing
    Write-Host "[OK] 下载完成" -ForegroundColor Green
    
    # 运行安装程序
    Write-Host ""
    Write-Host "[*] 启动安装程序..." -ForegroundColor Yellow
    Write-Host "[!] 请按照安装向导完成安装" -ForegroundColor Cyan
    Write-Host "[!] 建议安装到默认路径: $installPath" -ForegroundColor Cyan
    Write-Host ""
    
    Start-Process -FilePath $installerPath -Wait
    
    # 清理下载文件
    Remove-Item $installerPath -ErrorAction SilentlyContinue
    
    Write-Host ""
    Write-Host "========================================" -ForegroundColor Green
    Write-Host "安装程序已运行完成" -ForegroundColor Green
    Write-Host "========================================" -ForegroundColor Green
    Write-Host ""
    Write-Host "请确认:" -ForegroundColor Yellow
    Write-Host "1. Tesseract已安装到: $installPath" -ForegroundColor White
    Write-Host "2. 安装时勾选了'Chinese (Simplified)'语言包" -ForegroundColor White
    Write-Host ""
    Write-Host "然后重新运行此脚本完成配置" -ForegroundColor Cyan
    
} catch {
    Write-Host "[ERROR] 安装失败: $_" -ForegroundColor Red
    Write-Host ""
    Write-Host "请手动下载安装:" -ForegroundColor Yellow
    Write-Host "https://github.com/UB-Mannheim/tesseract/wiki" -ForegroundColor Cyan
}
