#!/usr/bin/env python3
"""
AI作文批改服务器 - 持久化版本
"""
import os
import sys
import io
import subprocess
import json
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import parse_qs, urlparse

# Fix encoding
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

# Check Tesseract
print("[*] Checking Tesseract...")
try:
    result = subprocess.run(['tesseract', '--version'], 
                          capture_output=True, text=True, timeout=5)
    TESSERACT_OK = result.returncode == 0
    print(f"[OK] Tesseract: {TESSERACT_OK}")
except:
    TESSERACT_OK = False
    print("[!] Tesseract not found")

# Check Kimi
print("[*] Checking Kimi API...")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
try:
    from corrector import EssayCorrector
    corrector = EssayCorrector()
    AI_OK = corrector.client is not None
    print(f"[OK] Kimi: {AI_OK}")
except Exception as e:
    print(f"[!] Kimi error: {e}")
    AI_OK = False
    corrector = None

print(f"\nServer Status:")
print(f"  OCR: {'Real' if TESSERACT_OK else 'Mock'}")
print(f"  AI: {'Real' if AI_OK else 'Mock'}")
print()

class Handler(BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):
        print(f"[{self.log_date_time_string()}] {args[0]}")
    
    def do_GET(self):
        parsed = urlparse(self.path)
        path = parsed.path
        
        if path == '/':
            self.serve_file('web/index.html', 'text/html')
        elif path == '/style.css':
            self.serve_file('web/style.css', 'text/css')
        elif path == '/app.js':
            self.serve_file('web/app.js', 'application/javascript')
        elif path == '/api/status':
            self.send_json({'ocr_available': TESSERACT_OK, 'corrector_available': AI_OK})
        else:
            self.send_error(404)
    
    def do_POST(self):
        parsed = urlparse(self.path)
        path = parsed.path
        
        if path == '/api/ocr':
            self.handle_ocr()
        elif path == '/api/correct':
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
        body = json.dumps(data).encode()
        self.send_response(200)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Content-Length', len(body))
        self.end_headers()
        self.wfile.write(body)
    
    def handle_ocr(self):
        try:
            # Read image
            length = int(self.headers.get('Content-Length', 0))
            data = self.rfile.read(length)
            
            temp = 'temp.png'
            with open(temp, 'wb') as f:
                f.write(data)
            
            print(f"[*] OCR: {len(data)} bytes")
            
            if TESSERACT_OK:
                # Real OCR
                result = subprocess.run(
                    ['tesseract', temp, 'stdout', '-l', 'eng'],
                    capture_output=True, text=True, timeout=30
                )
                text = result.stdout.strip()
                os.remove(temp)
                
                if text and len(text) > 20:
                    print(f"[OK] OCR: {len(text)} chars")
                    self.send_json({'success': True, 'text': text, 'mock': False})
                else:
                    print("[!] No text found")
                    self.send_json({'success': True, 'text': get_mock(), 'mock': True})
            else:
                os.remove(temp)
                self.send_json({'success': True, 'text': get_mock(), 'mock': True})
                
        except Exception as e:
            print(f"[ERROR] {e}")
            self.send_json({'success': False, 'error': str(e)})
    
    def handle_correct(self):
        try:
            length = int(self.headers.get('Content-Length', 0))
            body = json.loads(self.rfile.read(length))
            content = body.get('content', '')
            
            print(f"[*] Correct: {len(content)} chars")
            
            if AI_OK and corrector:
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
    return {"total_score": 85, "level": "良好", "dimensions": {}, "overall_comment": "不错"}

print("=" * 50)
print("Starting server on http://localhost:8080")
print("Press Ctrl+C to stop")
print("=" * 50)
print()

server = HTTPServer(('localhost', 8080), Handler)
try:
    server.serve_forever()
except KeyboardInterrupt:
    print("\nServer stopped")
    server.shutdown()
