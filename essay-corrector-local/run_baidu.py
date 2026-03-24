#!/usr/bin/env python3
"""
AI作文批改服务器 - 百度OCR版
"""
import os
import sys
import io
import json
from http.server import HTTPServer, BaseHTTPRequestHandler

# Fix encoding
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

# Load .env file first
env_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), '.env')
if os.path.exists(env_path):
    with open(env_path, 'r', encoding='utf-8') as f:
        for line in f:
            if line.strip() and not line.startswith('#') and '=' in line:
                key, value = line.strip().split('=', 1)
                os.environ[key] = value

# Import OCR and Corrector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from ocr_baidu import BaiduOCR
from corrector import EssayCorrector

# Initialize
print("=" * 60)
print("Initializing...")
print("=" * 60)

# Baidu OCR
print("\n[*] Baidu OCR:")
ocr = BaiduOCR()
if ocr.is_available():
    print("    [OK] Ready")
    OCR_OK = True
else:
    print("    [!] Not configured")
    print("    Set BAIDU_API_KEY and BAIDU_SECRET_KEY in .env")
    OCR_OK = False

# Kimi AI
print("\n[*] Kimi AI:")
try:
    corrector = EssayCorrector()
    AI_OK = corrector.client is not None
    print(f"    [{'OK' if AI_OK else 'X'}] {'Ready' if AI_OK else 'Not configured'}")
except Exception as e:
    print(f"    [X] Error: {e}")
    AI_OK = False
    corrector = None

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
            self.send_json({
                'ocr_available': OCR_OK,
                'corrector_available': AI_OK,
                'ocr_engine': 'baidu' if OCR_OK else 'mock'
            })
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
    
    def handle_ocr(self):
        try:
            length = int(self.headers.get('Content-Length', 0))
            data = self.rfile.read(length)
            
            temp = 'temp.png'
            with open(temp, 'wb') as f:
                f.write(data)
            
            print(f"[*] OCR: {len(data)} bytes")
            
            if OCR_OK:
                text, details = ocr.recognize_image(temp)
                if os.path.exists(temp):
                    os.remove(temp)
                
                # Check if it's mock text
                is_mock = '难忘的第一次' in text and len(text) > 500
                
                if is_mock:
                    print("[!] OCR returned mock text")
                    self.send_json({
                        'success': True,
                        'text': text,
                        'mock': True,
                        'message': 'Recognition failed, using sample text'
                    })
                else:
                    print(f"[OK] OCR: {len(text)} chars")
                    self.send_json({
                        'success': True,
                        'text': text,
                        'details': details,
                        'engine': 'baidu',
                        'mock': False
                    })
            else:
                os.remove(temp)
                self.send_json({
                    'success': True,
                    'text': get_mock_text(),
                    'mock': True,
                    'message': 'OCR not configured'
                })
        except Exception as e:
            print(f"[ERROR] OCR: {e}")
            self.send_json({'success': False, 'error': str(e)})
    
    def handle_correct(self):
        try:
            length = int(self.headers.get('Content-Length', 0))
            body = json.loads(self.rfile.read(length))
            content = body.get('content', '')
            
            print(f"[*] AI: {len(content)} chars")
            
            if AI_OK and corrector:
                result = corrector.correct(content, body.get('type', '记叙文'))
                print("[OK] AI done")
                self.send_json({'success': True, 'result': result, 'mock': False})
            else:
                self.send_json({
                    'success': True,
                    'result': get_mock_correction(),
                    'mock': True
                })
        except Exception as e:
            print(f"[ERROR] AI: {e}")
            self.send_json({'success': False, 'error': str(e)})

def get_mock_text():
    return """难忘的第一次

人生中有许多第一次..."""

def get_mock_correction():
    return {
        "total_score": 85,
        "level": "良好",
        "overall_comment": "不错"
    }

print("=" * 60)
print("Server: http://localhost:8080")
print("=" * 60)
print("\nPress Ctrl+C to stop\n")

server = HTTPServer(('localhost', 8080), Handler)
server.serve_forever()
