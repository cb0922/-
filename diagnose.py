#!/usr/bin/env python3
"""
诊断脚本 - 检查OCR和服务器状态
"""
import os
import sys
import io
import subprocess

if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

print("=" * 60)
print("诊断报告")
print("=" * 60)
print()

# 1. Check Python
print("[1] Python版本:")
print(f"    {sys.version}")
print()

# 2. Check Tesseract
print("[2] Tesseract状态:")
try:
    result = subprocess.run(['tesseract', '--version'], 
                          capture_output=True, text=True, timeout=5)
    if result.returncode == 0:
        print(f"    已安装: {result.stdout.split(chr(10))[0]}")
    else:
        print("    错误: 无法运行tesseract")
except Exception as e:
    print(f"    错误: {e}")
print()

# 3. Check languages
print("[3] Tesseract语言包:")
try:
    result = subprocess.run(['tesseract', '--list-langs'], 
                          capture_output=True, text=True, timeout=5)
    langs = [l.strip() for l in result.stdout.split('\n')[1:] if l.strip()]
    print(f"    已安装: {', '.join(langs)}")
    if 'chi_sim' in langs:
        print("    [OK] 中文语言包已安装")
    else:
        print("    [!] 缺少中文语言包(chi_sim)")
except Exception as e:
    print(f"    错误: {e}")
print()

# 4. Test OCR with sample
print("[4] OCR测试:")
test_file = 'test_ocr.png'
if os.path.exists(test_file):
    try:
        result = subprocess.run(['tesseract', test_file, 'stdout', '-l', 'eng'],
                              capture_output=True, text=True, timeout=10)
        text = result.stdout.strip()
        print(f"    识别结果: {text[:100]}...")
        print(f"    长度: {len(text)} 字符")
    except Exception as e:
        print(f"    错误: {e}")
else:
    print(f"    跳过(未找到测试图片: {test_file})")
print()

# 5. Check Kimi API
print("[5] Kimi API状态:")
try:
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from corrector import EssayCorrector
    c = EssayCorrector()
    if c.client:
        print("    [OK] API已配置")
    else:
        print("    [!] API未配置")
except Exception as e:
    print(f"    错误: {e}")
print()

# 6. Check server file
print("[6] 服务器文件:")
server_files = ['server.py', 'app.py', 'web/index.html']
for f in server_files:
    if os.path.exists(f):
        size = os.path.getsize(f)
        print(f"    [OK] {f} ({size} bytes)")
    else:
        print(f"    [MISSING] {f}")
print()

print("=" * 60)
print("诊断完成")
print("=" * 60)
print()
input("按回车键退出...")
