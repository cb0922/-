#!/usr/bin/env python3
import base64
import requests
from PIL import Image, ImageDraw, ImageFont

# Create test image
img = Image.new('RGB', (400, 100), color='white')
draw = ImageDraw.Draw(img)
try:
    font = ImageFont.truetype('simhei.ttf', 30)
except:
    font = ImageFont.load_default()
draw.text((50, 30), 'Hello World', fill='black', font=font)
img.save('test_img.png')
print("[OK] Created test image")

# Test OCR API
with open('test_img.png', 'rb') as f:
    data = f.read()

print(f"[*] Sending {len(data)} bytes to OCR API...")
resp = requests.post('http://localhost:8080/api/ocr', data=data, timeout=30)
print(f"[*] Status: {resp.status_code}")

result = resp.json()
print(f"[*] Mock: {result.get('mock', 'N/A')}")
print(f"[*] Engine: {result.get('engine', 'N/A')}")
print(f"[*] Text preview: {result.get('text', 'N/A')[:200]}")

if result.get('mock'):
    print("\n[X] WARNING: Still using MOCK mode!")
else:
    print("\n[OK] Using real Baidu OCR!")
