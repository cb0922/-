#!/usr/bin/env python3
"""
重新下载Tesseract中文语言包
使用国内镜像源
"""
import os
import sys
import io
import urllib.request
import ssl

if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

# 目标路径
TARGET_DIR = r'C:\Program Files\Tesseract-OCR\tessdata'
TARGET_FILE = os.path.join(TARGET_DIR, 'chi_sim.traineddata')

# 国内镜像源
MIRRORS = [
    "https://gitcode.net/mirrors/tesseract-ocr/tessdata/raw/main/chi_sim.traineddata",
    "https://ghproxy.com/https://raw.githubusercontent.com/tesseract-ocr/tessdata/main/chi_sim.traineddata",
    "https://raw.gitmirror.com/tesseract-ocr/tessdata/main/chi_sim.traineddata",
]

print("=" * 60)
print("Tesseract中文语言包重新安装工具")
print("=" * 60)
print()

# 检查目录
if not os.path.exists(TARGET_DIR):
    print(f"[错误] Tesseract目录不存在: {TARGET_DIR}")
    input("按回车键退出...")
    sys.exit(1)

print(f"[*] 目标目录: {TARGET_DIR}")
print(f"[*] 文件大小: 约 40 MB")
print()

# 如果文件已存在，先删除
if os.path.exists(TARGET_FILE):
    print("[*] 删除旧文件...")
    os.remove(TARGET_FILE)

# 下载文件
success = False
for i, url in enumerate(MIRRORS, 1):
    print(f"\n[*] 尝试镜像源 {i}/{len(MIRRORS)}...")
    print(f"    {url[:60]}...")
    
    try:
        # 创建SSL上下文
        ssl_context = ssl.create_default_context()
        ssl_context.check_hostname = False
        ssl_context.verify_mode = ssl.CERT_NONE
        
        # 下载
        print("[*] 下载中...")
        
        def report_progress(block_num, block_size, total_size):
            downloaded = block_num * block_size
            if total_size > 0:
                percent = min(100, (downloaded / total_size) * 100)
                mb = downloaded / 1024 / 1024
                total_mb = total_size / 1024 / 1024
                print(f"\r    进度: {percent:.1f}% ({mb:.1f}/{total_mb:.1f} MB)", end='', flush=True)
        
        urllib.request.urlretrieve(url, TARGET_FILE, reporthook=report_progress)
        print()  # 换行
        
        # 验证文件
        if os.path.exists(TARGET_FILE):
            file_size = os.path.getsize(TARGET_FILE)
            file_size_mb = file_size / 1024 / 1024
            
            if file_size > 40000000:  # 大于40MB
                print(f"[OK] 下载成功!")
                print(f"    文件: {TARGET_FILE}")
                print(f"    大小: {file_size_mb:.2f} MB")
                success = True
                break
            else:
                print(f"[!] 文件不完整 ({file_size_mb:.2f} MB)")
                os.remove(TARGET_FILE)
        
    except Exception as e:
        print(f"\n[!] 下载失败: {e}")
        if os.path.exists(TARGET_FILE):
            os.remove(TARGET_FILE)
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
    print("    3. 测试OCR识别中文")
else:
    print("=" * 60)
    print("[!] 自动下载失败")
    print("=" * 60)
    print()
    print("请手动下载:")
    print("    1. 访问 https://github.com/tesseract-ocr/tessdata")
    print("    2. 点击 chi_sim.traineddata")
    print("    3. 点击 Download 按钮下载")
    print(f"    4. 复制到: {TARGET_DIR}")
    print()
    print("或使用Tesseract安装程序重新安装:")
    print("    1. 打开'应用和功能'")
    print("    2. 找到 Tesseract-OCR，点击'修改'")
    print("    3. 展开'Language data'，勾选'Chinese (Simplified)'")
    print("    4. 点击 Install")

print()
input("按回车键退出...")
