#!/usr/bin/env python3
"""
调试版服务器 - 强制使用百度OCR
"""
import os
import sys
import io
import json
import base64
import re
import requests
from http.server import HTTPServer, BaseHTTPRequestHandler

# Fix encoding
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

# Load .env
env_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), '.env')
if os.path.exists(env_path):
    with open(env_path, 'r', encoding='utf-8') as f:
        for line in f:
            if line.strip() and not line.startswith('#') and '=' in line:
                key, value = line.strip().split('=', 1)
                os.environ[key] = value

print("=" * 60)
print("Debug Server - 强制使用百度OCR")
print("=" * 60)
print()

# Baidu OCR credentials
BAIDU_API_KEY = os.getenv('BAIDU_API_KEY', '')
BAIDU_SECRET_KEY = os.getenv('BAIDU_SECRET_KEY', '')

print(f"[*] API Key: {BAIDU_API_KEY[:10]}..." if BAIDU_API_KEY else "[*] API Key: NOT SET")
print(f"[*] Secret Key: {BAIDU_SECRET_KEY[:10]}..." if BAIDU_SECRET_KEY else "[*] Secret Key: NOT SET")

# Get access token
access_token = None
if BAIDU_API_KEY and BAIDU_SECRET_KEY:
    try:
        url = "https://aip.baidubce.com/oauth/2.0/token"
        params = {
            "grant_type": "client_credentials",
            "client_id": BAIDU_API_KEY,
            "client_secret": BAIDU_SECRET_KEY
        }
        response = requests.post(url, params=params, timeout=10)
        result = response.json()
        if 'access_token' in result:
            access_token = result['access_token']
            print("[OK] 百度OCR认证成功")
        else:
            print(f"[X] 认证失败: {result}")
    except Exception as e:
        print(f"[X] 认证错误: {e}")

OCR_OK = access_token is not None

# Kimi
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from corrector import EssayCorrector
corrector = EssayCorrector()
AI_OK = corrector.client is not None
print(f"[{'OK' if AI_OK else 'X'}] Kimi AI")

print(f"\nStatus: OCR={'OK' if OCR_OK else 'FAIL'}, AI={'OK' if AI_OK else 'FAIL'}")
print()

class Handler(BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):
        print(f"[{self.log_date_time_string()}] {args[0]}")
    
    def do_GET(self):
        if self.path == '/':
            self.serve_file('web/index.html', 'text/html')
        elif self.path == '/style.css':
            self.serve_file('web/style.css', 'text/css')
        elif self.path == '/app.js':
            self.serve_file('web/app.js', 'application/javascript')
        elif self.path == '/api/status':
            self.send_json({'ocr_available': OCR_OK, 'corrector_available': AI_OK})
        else:
            self.send_error(404)
    
    def do_POST(self):
        if self.path == '/api/ocr':
            self.handle_ocr()
        elif self.path == '/api/correct':
            self.handle_correct()
        else:
            self.send_error(404)
    
    def serve_file(self, path, ctype):
        try:
            with open(path, 'rb') as f:
                data = f.read()
            self.send_response(200)
            self.send_header('Content-Type', ctype)
            self.end_headers()
            self.wfile.write(data)
        except:
            self.send_error(404)
    
    def send_json(self, data):
        body = json.dumps(data, ensure_ascii=False).encode()
        self.send_response(200)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.end_headers()
        self.wfile.write(body)
    
    def parse_multipart(self, content_type, body):
        """Parse multipart/form-data to extract file"""
        # Extract boundary
        match = re.search(r'boundary=([^;\s]+)', content_type)
        if not match:
            return None
        boundary = match.group(1)
        
        # Find file content
        parts = body.split(b'--' + boundary.encode())
        for part in parts:
            if b'Content-Disposition' in part and b'filename=' in part:
                # Find the data after headers
                header_end = part.find(b'\r\n\r\n')
                if header_end > 0:
                    return part[header_end + 4:].rstrip(b'\r\n')
        return None
    
    def handle_ocr(self):
        global access_token
        try:
            length = int(self.headers.get('Content-Length', 0))
            body = self.rfile.read(length)
            
            print(f"[*] Received {len(body)} bytes")
            
            # Check if multipart
            content_type = self.headers.get('Content-Type', '')
            if 'multipart/form-data' in content_type:
                data = self.parse_multipart(content_type, body)
                if data is None:
                    print("[X] Failed to parse multipart")
                    self.send_json({'success': False, 'error': 'Invalid multipart data'})
                    return
                print(f"[*] Extracted image: {len(data)} bytes from multipart")
            else:
                # Raw binary data
                data = body
                print(f"[*] Raw image data: {len(data)} bytes")
            
            if not OCR_OK or not access_token:
                print("[X] OCR not available")
                self.send_json({'success': True, 'text': get_mock(), 'mock': True})
                return
            
            # Call Baidu OCR
            print("[*] Calling Baidu OCR API...")
            url = f"https://aip.baidubce.com/rest/2.0/ocr/v1/accurate_basic?access_token={access_token}"
            
            headers = {'Content-Type': 'application/x-www-form-urlencoded'}
            payload = {
                'image': base64.b64encode(data).decode(),
                'language_type': 'CHN_ENG',
                'detect_direction': 'true'
            }
            
            response = requests.post(url, headers=headers, data=payload, timeout=30)
            result = response.json()
            
            print(f"[*] Baidu response keys: {list(result.keys())}")
            
            if 'words_result' in result:
                texts = [item['words'] for item in result['words_result']]
                full_text = '\n'.join(texts)
                print(f"[OK] Recognized: {len(full_text)} chars, {len(texts)} lines")
                self.send_json({
                    'success': True,
                    'text': full_text,
                    'engine': 'baidu',
                    'mock': False
                })
            else:
                error = result.get('error_msg', 'Unknown error')
                print(f"[X] Baidu error: {error}")
                self.send_json({'success': True, 'text': get_mock(), 'mock': True, 'error': error})
                
        except Exception as e:
            print(f"[ERROR] {e}")
            import traceback
            traceback.print_exc()
            self.send_json({'success': False, 'error': str(e)})
    
    def handle_correct(self):
        try:
            length = int(self.headers.get('Content-Length', 0))
            body = json.loads(self.rfile.read(length))
            content = body.get('content', '')
            
            print(f"[*] AI: {len(content)} chars")
            
            if AI_OK:
                result = corrector.correct(content, body.get('type', '记叙文'))
                print("[OK] AI done")
                self.send_json({'success': True, 'result': result, 'mock': False})
            else:
                self.send_json({'success': True, 'result': get_mock_corr(), 'mock': True})
        except Exception as e:
            print(f"[ERROR] {e}")
            self.send_json({'success': False, 'error': str(e)})

def get_mock():
    return "难忘的第一次\n\n人生中有许多第一次..."

def get_mock_corr():
    return {"total_score": 85, "level": "良好", "overall_comment": "不错"}

print("=" * 60)
print("Server: http://localhost:8080")
print("=" * 60)
print("\nPress Ctrl+C to stop\n")

server = HTTPServer(('localhost', 8080), Handler)
server.serve_forever()
