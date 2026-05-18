#!/usr/bin/env python3
"""
AI作文批改服务器 - 百度OCR版 (无缓冲版)
"""
import os
import sys
import io
import json
from http.server import HTTPServer, BaseHTTPRequestHandler

# Fix encoding and flush
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', line_buffering=True)

print("=" * 60, flush=True)
print("AI作文批改工具 - 百度OCR版", flush=True)
print("=" * 60, flush=True)
print(flush=True)

# Load .env file
print("[*] 加载配置文件...", flush=True)
env_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), '.env')
if os.path.exists(env_path):
    with open(env_path, 'r', encoding='utf-8') as f:
        for line in f:
            if line.strip() and not line.startswith('#') and '=' in line:
                key, value = line.strip().split('=', 1)
                os.environ[key] = value
    print("[OK] 配置加载完成", flush=True)
else:
    print("[!] 未找到.env文件", flush=True)

# Import OCR and Corrector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

print("[*] 初始化OCR引擎...", flush=True)
from ocr_baidu import BaiduOCR
ocr = BaiduOCR()
OCR_OK = ocr.is_available()
if OCR_OK:
    print("[OK] 百度OCR已就绪", flush=True)
else:
    print("[X] 百度OCR初始化失败", flush=True)

print("[*] 初始化AI批改...", flush=True)
from corrector import EssayCorrector
try:
    corrector = EssayCorrector()
    AI_OK = corrector.client is not None
    if AI_OK:
        print("[OK] Kimi AI已就绪", flush=True)
    else:
        print("[X] Kimi AI未配置", flush=True)
except Exception as e:
    print(f"[X] Kimi AI错误: {e}", flush=True)
    AI_OK = False
    corrector = None

print(flush=True)
print("=" * 60, flush=True)
print(f"状态: OCR={'正常' if OCR_OK else '失败'}, AI={'正常' if AI_OK else '失败'}", flush=True)
print("=" * 60, flush=True)
print(flush=True)

class Handler(BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):
        print(f"[{self.log_date_time_string()}] {args[0]}", flush=True)
    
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
            
            print(f"[*] OCR请求: {len(data)} bytes", flush=True)
            
            if OCR_OK:
                text, details = ocr.recognize_image(temp)
                if os.path.exists(temp):
                    os.remove(temp)
                
                # Check if it's mock text
                is_mock = '难忘的第一次' in text and len(text) > 500
                
                if is_mock:
                    print("[!] OCR返回模拟文本", flush=True)
                    self.send_json({
                        'success': True,
                        'text': text,
                        'mock': True,
                        'message': '识别失败，使用示例文本'
                    })
                else:
                    print(f"[OK] OCR识别: {len(text)} 字符", flush=True)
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
                    'message': 'OCR未配置'
                })
        except Exception as e:
            print(f"[ERROR] OCR: {e}", flush=True)
            self.send_json({'success': False, 'error': str(e)})
    
    def handle_correct(self):
        try:
            length = int(self.headers.get('Content-Length', 0))
            body = json.loads(self.rfile.read(length))
            content = body.get('content', '')
            
            print(f"[*] AI批改: {len(content)} 字符", flush=True)
            
            if AI_OK and corrector:
                result = corrector.correct(content, body.get('type', '记叙文'))
                print("[OK] AI批改完成", flush=True)
                self.send_json({'success': True, 'result': result, 'mock': False})
            else:
                self.send_json({
                    'success': True,
                    'result': get_mock_correction(),
                    'mock': True
                })
        except Exception as e:
            print(f"[ERROR] AI: {e}", flush=True)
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

print("服务器启动中...", flush=True)
print("本机访问: http://localhost:8080", flush=True)
print("局域网访问: http://<本机IP>:8080", flush=True)
print("按 Ctrl+C 停止", flush=True)
print(flush=True)

server = HTTPServer(('0.0.0.0', 8080), Handler)
server.serve_forever()
