#!/usr/bin/env python3
"""
检查服务器配置
"""
import os
import sys
import io

if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

print("=" * 60)
print("服务器配置检查")
print("=" * 60)
print()

# Load .env
env_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), '.env')
print(f"[*] .env文件: {env_path}")
print(f"    存在: {os.path.exists(env_path)}")

if os.path.exists(env_path):
    with open(env_path, 'r', encoding='utf-8') as f:
        content = f.read()
        print(f"    内容长度: {len(content)} 字符")
        if 'BAIDU_API_KEY' in content:
            print("    [OK] 包含 BAIDU_API_KEY")
        else:
            print("    [X] 缺少 BAIDU_API_KEY")

print()

# Check environment
print("[*] 环境变量:")
print(f"    BAIDU_API_KEY: {os.getenv('BAIDU_API_KEY', 'Not set')[:15]}..." if os.getenv('BAIDU_API_KEY') else "    BAIDU_API_KEY: Not set")
print(f"    KIMI_API_KEY: {os.getenv('KIMI_API_KEY', 'Not set')[:15]}..." if os.getenv('KIMI_API_KEY') else "    KIMI_API_KEY: Not set")

print()

# Test OCR
print("[*] 百度OCR测试:")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ocr_baidu import BaiduOCR
ocr = BaiduOCR()
print(f"    Available: {ocr.is_available()}")

if ocr.is_available():
    # Test with a simple image
    from PIL import Image, ImageDraw
    img = Image.new('RGB', (400, 100), color='white')
    draw = ImageDraw.Draw(img)
    draw.text((10, 10), 'Hello World', fill='black')
    img.save('test_simple.png')
    
    text, details = ocr.recognize_image('test_simple.png')
    print(f"    测试识别: {text[:50]}...")
    print(f"    长度: {len(text)}")

print()
input("按回车键退出...")
