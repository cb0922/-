#!/usr/bin/env python3
"""
Tesseract 中文语言包下载工具
"""
import os
import sys
import io
import ssl
import urllib.request
from pathlib import Path

# 修复Windows编码
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

def download_chi_sim():
    """下载中文语言包"""
    print("=" * 60)
    print("Tesseract 中文语言包下载工具")
    print("=" * 60)
    print()
    
    # 目标路径
    tessdata_dir = r'C:\Program Files\Tesseract-OCR\tessdata'
    target_file = os.path.join(tessdata_dir, 'chi_sim.traineddata')
    
    # 检查是否已存在
    if os.path.exists(target_file):
        print(f"[OK] 中文语言包已存在: {target_file}")
        print(f"文件大小: {os.path.getsize(target_file) / 1024 / 1024:.2f} MB")
        return True
    
    # 检查目录是否存在
    if not os.path.exists(tessdata_dir):
        print(f"[错误] Tesseract目录不存在: {tessdata_dir}")
        print("请确认Tesseract已正确安装")
        return False
    
    # 下载地址
    urls = [
        "https://github.com/tesseract-ocr/tessdata/raw/main/chi_sim.traineddata",
        "https://raw.githubusercontent.com/tesseract-ocr/tessdata/main/chi_sim.traineddata",
        "https://gitcode.com/mirrors/tesseract-ocr/tessdata/raw/main/chi_sim.traineddata",
    ]
    
    # 创建SSL上下文（忽略证书验证）
    ssl_context = ssl.create_default_context()
    ssl_context.check_hostname = False
    ssl_context.verify_mode = ssl.CERT_NONE
    
    print(f"[*] 目标目录: {tessdata_dir}")
    print(f"[*] 文件大小: 约 40 MB")
    print()
    
    # 尝试下载
    for i, url in enumerate(urls, 1):
        print(f"[*] 尝试下载源 {i}/{len(urls)}...")
        print(f"    {url}")
        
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
                
                with open(target_file, 'wb') as f:
                    while True:
                        chunk = response.read(chunk_size)
                        if not chunk:
                            break
                        f.write(chunk)
                        downloaded += len(chunk)
                        
                        if total_size > 0:
                            percent = (downloaded / total_size) * 100
                            print(f"\r    进度: {percent:.1f}% ({downloaded/1024/1024:.1f} MB / {total_size/1024/1024:.1f} MB)", end='', flush=True)
                
                print()  # 换行
            
            # 验证文件
            if os.path.exists(target_file) and os.path.getsize(target_file) > 1000000:
                file_size = os.path.getsize(target_file) / 1024 / 1024
                print(f"[OK] 下载成功!")
                print(f"    文件: {target_file}")
                print(f"    大小: {file_size:.2f} MB")
                return True
            else:
                print(f"[错误] 文件下载不完整")
                if os.path.exists(target_file):
                    os.remove(target_file)
                
        except Exception as e:
            print(f"[错误] 下载失败: {e}")
            if os.path.exists(target_file):
                os.remove(target_file)
            continue
    
    print()
    print("[错误] 所有下载源都失败了")
    return False

def verify_installation():
    """验证安装"""
    print()
    print("=" * 60)
    print("验证安装")
    print("=" * 60)
    print()
    
    import subprocess
    
    try:
        result = subprocess.run(['tesseract', '--list-langs'], 
                              capture_output=True, text=True)
        if result.returncode == 0:
            print("[OK] 可用语言包:")
            for line in result.stdout.strip().split('\n')[1:]:
                if line.strip():
                    print(f"  - {line}")
            
            if 'chi_sim' in result.stdout:
                print()
                print("[OK] 中文语言包 (chi_sim) 安装成功!")
                return True
            else:
                print()
                print("[!] 未找到中文语言包")
                return False
        else:
            print(f"[错误] 验证失败: {result.stderr}")
            return False
    except Exception as e:
        print(f"[错误] 无法运行tesseract: {e}")
        return False

def main():
    # 下载语言包
    if download_chi_sim():
        # 验证安装
        if verify_installation():
            print()
            print("=" * 60)
            print("[OK] 中文语言包配置完成!")
            print("=" * 60)
            print()
            print("现在可以识别中文作文图片了!")
            print()
            print("启动Web服务器:")
            print("  python web_server.py")
        else:
            print()
            print("[!] 请检查Tesseract安装")
    else:
        print()
        print("=" * 60)
        print("[!] 自动下载失败")
        print("=" * 60)
        print()
        print("请手动下载:")
        print("1. 访问: https://github.com/tesseract-ocr/tessdata")
        print("2. 下载: chi_sim.traineddata")
        print("3. 复制到: C:\\Program Files\\Tesseract-OCR\\tessdata\\")
    
    print()
    input("按回车键退出...")

if __name__ == '__main__':
    main()
