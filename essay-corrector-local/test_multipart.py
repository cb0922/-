#!/usr/bin/env python3
import requests
from PIL import Image, ImageDraw, ImageFont
import io

# Create test image
img = Image.new('RGB', (400, 100), color='white')
draw = ImageDraw.Draw(img)
try:
    font = ImageFont.truetype('simhei.ttf', 30)
except:
    font = ImageFont.load_default()
draw.text((50, 30), 'Hello World 测试', fill='black', font=font)

# Save to bytes buffer
buf = io.BytesIO()
img.save(buf, format='PNG')
buf.seek(0)

print("[*] Testing multipart upload...")

# Test with multipart (like browser)
files = {'image': ('test.png', buf, 'image/png')}
resp = requests.post('http://localhost:8080/api/ocr', files=files, timeout=30)

print(f"[*] Status: {resp.status_code}")
result = resp.json()
print(f"[*] Mock: {result.get('mock', 'N/A')}")
print(f"[*] Engine: {result.get('engine', 'N/A')}")
print(f"[*] Text: {result.get('text', 'N/A')[:200]}")

if result.get('mock'):
    print("\n[X] Still using MOCK mode!")
else:
    print("\n[OK] Using real Baidu OCR!")
