#!/usr/bin/env python3
"""
Tesseract 中文语言包下载工具 - 国内镜像版
"""
import os
import sys
import io

def main():
    print("=" * 60)
    print("中文语言包下载指南")
    print("=" * 60)
    print()
    
    target_dir = r'C:\Program Files\Tesseract-OCR\tessdata'
    target_file = os.path.join(target_dir, 'chi_sim.traineddata')
    
    # 检查是否已存在
    if os.path.exists(target_file):
        print(f"[OK] 中文语言包已存在!")
        print(f"路径: {target_file}")
        print(f"大小: {os.path.getsize(target_file) / 1024 / 1024:.2f} MB")
        input("\n按回车键退出...")
        return
    
    print("由于网络限制，请手动下载中文语言包:\n")
    
    print("=" * 60)
    print("方法1: 浏览器下载（推荐）")
    print("=" * 60)
    print()
    print("下载地址:")
    print("  https://gitcode.com/gh_mirrors/tessdata/tessdata/raw/main/chi_sim.traineddata")
    print()
    print("或:")
    print("  https://gh.api.99988866.xyz/https://github.com/tesseract-ocr/tessdata/raw/main/chi_sim.traineddata")
    print()
    
    print("=" * 60)
    print("方法2: 使用下载工具")
    print("=" * 60)
    print()
    print("迅雷/IDM下载:")
    print("  https://github.com/tesseract-ocr/tessdata/raw/main/chi_sim.traineddata")
    print()
    
    print("=" * 60)
    print("方法3: 重新运行Tesseract安装程序")
    print("=" * 60)
    print()
    print("1. 打开'应用和功能'")
    print("2. 找到 Tesseract-OCR")
    print("3. 点击'修改'")
    print("4. 展开'Language data'")
    print("5. 勾选'Chinese (Simplified)'")
    print("6. 点击Install")
    print()
    
    print("=" * 60)
    print("安装位置")
    print("=" * 60)
    print()
    print(f"将下载的 chi_sim.traineddata 复制到:")
    print(f"  {target_dir}")
    print()
    
    # 检查目录
    if os.path.exists(target_dir):
        print("[OK] 目标目录存在")
    else:
        print("[!] 目标目录不存在，请确认Tesseract已安装")
    
    print()
    print("=" * 60)
    print("验证安装")
    print("=" * 60)
    print()
    print("复制完成后，在CMD中运行:")
    print("  tesseract --list-langs")
    print()
    print("应该显示 chi_sim")
    print()
    
    input("按回车键退出...")

if __name__ == '__main__':
    main()
