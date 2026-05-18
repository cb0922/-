#!/usr/bin/env python3
"""
Tesseract中文语言包自动下载安装脚本
"""
import os
import sys
import io
import urllib.request
import ssl

if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

# 配置
TESSDATA_DIR = r'C:\Program Files\Tesseract-OCR\tessdata'
CHI_SIM_FILE = os.path.join(TESSDATA_DIR, 'chi_sim.traineddata')

# 下载源（多个备选）
DOWNLOAD_URLS = [
    "https://github.com/tesseract-ocr/tessdata/raw/main/chi_sim.traineddata",
    "https://raw.githubusercontent.com/tesseract-ocr/tessdata/main/chi_sim.traineddata",
    "https://gitcode.com/gh_mirrors/tessdata/tessdata/raw/main/chi_sim.traineddata",
]

print("=" * 60)
print("Tesseract中文语言包安装工具")
print("=" * 60)
print()

# 检查是否已安装
if os.path.exists(CHI_SIM_FILE):
    size = os.path.getsize(CHI_SIM_FILE) / 1024 / 1024
    print(f"[OK] 中文语言包已存在！")
    print(f"    位置: {CHI_SIM_FILE}")
    print(f"    大小: {size:.2f} MB")
    print()
    input("按回车键退出...")
    sys.exit(0)

# 检查目录
if not os.path.exists(TESSDATA_DIR):
    print(f"[错误] Tesseract目录不存在: {TESSDATA_DIR}")
    print("    请确认Tesseract已正确安装")
    input("按回车键退出...")
    sys.exit(1)

print(f"[*] 目标目录: {TESSDATA_DIR}")
print(f"[*] 文件大小: 约 40 MB")
print()

# 创建SSL上下文（忽略证书验证）
ssl_context = ssl.create_default_context()
ssl_context.check_hostname = False
ssl_context.verify_mode = ssl.CERT_NONE

# 尝试下载
success = False
for i, url in enumerate(DOWNLOAD_URLS, 1):
    print(f"[*] 尝试下载源 {i}/{len(DOWNLOAD_URLS)}...")
    print(f"    {url[:60]}...")
    
    try:
        # 创建请求
        req = urllib.request.Request(url, headers={
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.0'
        })
        
        # 下载文件
        print(f"[*] 下载中...")
        
        with urllib.request.urlopen(req, context=ssl_context, timeout=300) as response:
            total_size = int(response.headers.get('Content-Length', 0))
            downloaded = 0
            chunk_size = 1024 * 1024  # 1MB
            
            with open(CHI_SIM_FILE, 'wb') as f:
                while True:
                    chunk = response.read(chunk_size)
                    if not chunk:
                        break
                    f.write(chunk)
                    downloaded += len(chunk)
                    
                    if total_size > 0:
                        percent = (downloaded / total_size) * 100
                        mb = downloaded / 1024 / 1024
                        total_mb = total_size / 1024 / 1024
                        print(f"\r    进度: {percent:.1f}% ({mb:.1f}/{total_mb:.1f} MB)", end='', flush=True)
            
            print()  # 换行
        
        # 验证文件
        if os.path.exists(CHI_SIM_FILE) and os.path.getsize(CHI_SIM_FILE) > 10000000:
            file_size = os.path.getsize(CHI_SIM_FILE) / 1024 / 1024
            print(f"[OK] 下载成功!")
            print(f"    文件: {CHI_SIM_FILE}")
            print(f"    大小: {file_size:.2f} MB")
            success = True
            break
        else:
            print(f"[!] 文件下载不完整")
            if os.path.exists(CHI_SIM_FILE):
                os.remove(CHI_SIM_FILE)
            
    except Exception as e:
        print(f"[!] 下载失败: {e}")
        if os.path.exists(CHI_SIM_FILE):
            os.remove(CHI_SIM_FILE)
        continue

print()

if success:
    print("=" * 60)
    print("[OK] 中文语言包安装完成!")
    print("=" * 60)
    print()
    print("请验证安装:")
    print("    1. 运行 diagnose.py")
    print("    2. 确认 chi_sim 显示为已安装")
    print("    3. 重启服务器测试OCR")
else:
    print("=" * 60)
    print("[!] 自动下载失败")
    print("=" * 60)
    print()
    print("请手动下载:")
    print("    1. 访问: https://github.com/tesseract-ocr/tessdata")
    print("    2. 下载: chi_sim.traineddata")
    print(f"    3. 复制到: {TESSDATA_DIR}")

print()
input("按回车键退出...")
