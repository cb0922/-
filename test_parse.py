#!/usr/bin/env python3
import re

# Simulate what the browser sends
boundary = "----WebKitFormBoundary7MA4YWxkTrZu0gW"
body = f"""------WebKitFormBoundary7MA4YWxkTrZu0gW
Content-Disposition: form-data; name="image"; filename="test.png"
Content-Type: image/png

<PNG_DATA_HERE>
------WebKitFormBoundary7MA4YWxkTrZu0gW--
""".replace("\n", "\r\n").encode()

# Replace placeholder with actual PNG data
from PIL import Image, ImageDraw, ImageFont
import io
img = Image.new('RGB', (100, 50), color='white')
draw = ImageDraw.Draw(img)
draw.text((10, 10), 'Hi', fill='black')
buf = io.BytesIO()
img.save(buf, format='PNG')
png_data = buf.getvalue()

body = body.replace(b"<PNG_DATA_HERE>", png_data)

print(f"Total body size: {len(body)} bytes")
print(f"First 200 bytes: {body[:200]}")

# Test parsing
def parse_multipart(content_type, body):
    match = re.search(r'boundary=([^;\\s]+)', content_type)
    if not match:
        print("No boundary found")
        return None
    boundary = match.group(1)
    print(f"Boundary: {boundary}")
    
    parts = body.split(b'--' + boundary.encode())
    print(f"Found {len(parts)} parts")
    
    for i, part in enumerate(parts):
        print(f"Part {i}: {len(part)} bytes, has Content-Disposition: {b'Content-Disposition' in part}")
        if b'Content-Disposition' in part and b'filename=' in part:
            header_end = part.find(b'\r\n\r\n')
            if header_end > 0:
                data = part[header_end + 4:].rstrip(b'\r\n')
                print(f"Found file data: {len(data)} bytes")
                return data
    return None

content_type = f"multipart/form-data; boundary={boundary}"
result = parse_multipart(content_type, body)
print(f"\nExtracted: {len(result) if result else 0} bytes")
