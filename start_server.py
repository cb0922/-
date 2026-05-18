#!/usr/bin/env python3
"""
简化版Web服务器启动脚本
"""
import os
import sys
import io
import json
from pathlib import Path
from http.server import HTTPServer, SimpleHTTPRequestHandler

# 修复Windows编码
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

# 更改到web目录
web_dir = Path(__file__).parent / 'web'
os.chdir(web_dir)

print("=" * 60)
print("AI作文批改工具 - Web服务器")
print("=" * 60)
print(f"\n服务目录: {web_dir}")
print("\n启动中...")

# 创建服务器
port = 8080
server = HTTPServer(('localhost', port), SimpleHTTPRequestHandler)

print(f"\n{'='*60}")
print(f"服务器已启动: http://localhost:{port}")
print(f"{'='*60}")
print("\n请用浏览器访问上述地址")
print("按 Ctrl+C 停止服务器\n")

try:
    server.serve_forever()
except KeyboardInterrupt:
    print("\n\n服务器已停止")
    server.shutdown()
