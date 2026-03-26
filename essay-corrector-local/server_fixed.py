#!/usr/bin/env python3
"""
AI作文批改服务器 - 修复版（无cgi依赖）
"""
import os
import sys
import io
import json
import tempfile
import time
import uuid
from http.server import HTTPServer, BaseHTTPRequestHandler
from concurrent.futures import ThreadPoolExecutor

# Fix encoding
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', line_buffering=True)

print("=" * 60)
print("AI作文批改工具 - 修复版")
print("=" * 60)
print()

# Load config
env_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), '.env')
if os.path.exists(env_path):
    with open(env_path, 'r', encoding='utf-8') as f:
        for line in f:
            if line.strip() and not line.startswith('#') and '=' in line:
                key, value = line.strip().split('=', 1)
                os.environ[key] = value
    print("[OK] 配置加载完成")
else:
    print("[!] 未找到.env文件")

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Init OCR
print("[*] 初始化OCR引擎...")
try:
    from ocr_baidu import BaiduOCR
    ocr = BaiduOCR()
    OCR_OK = ocr.is_available()
    if OCR_OK:
        print("[OK] 百度OCR已就绪")
    else:
        print("[!] 百度OCR未配置")
except Exception as e:
    print(f"[X] OCR加载失败: {e}")
    OCR_OK = False
    ocr = None

# 初始化图像预处理
print("[*] 初始化图像预处理...")
try:
    from image_preprocess import ImagePreprocessor
    PREPROCESS_OK = True
    print("[OK] 图像预处理已就绪")
except Exception as e:
    print(f"[!] 图像预处理未加载: {e}")
    PREPROCESS_OK = False

# Init AI
print("[*] 初始化AI批改...")
try:
    from corrector_v2 import EssayCorrectorV2
    corrector = EssayCorrectorV2()
    AI_OK = corrector.client is not None
    if AI_OK:
        print("[OK] Kimi AI V2 已就绪")
    else:
        print("[!] Kimi AI 未配置，使用模拟模式")
except Exception as e:
    print(f"[X] AI加载失败: {e}")
    AI_OK = False
    corrector = None

print()
print("=" * 60)
print(f"状态: OCR={'正常' if OCR_OK else '模拟'}, AI={'正常' if AI_OK else '模拟'}")
print("=" * 60)
print()

# ========== 异步批量处理 ==========
batch_tasks = {}
batch_executor = ThreadPoolExecutor(max_workers=3)

def process_batch_task(task_id, essays, default_grade, default_type):
    """后台处理批量任务"""
    total = len(essays)
    results = []
    
    for i, essay in enumerate(essays):
        try:
            if AI_OK and corrector:
                result = corrector.correct(
                    content=essay['content'],
                    essay_type=essay.get('type', default_type),
                    grade=essay.get('grade', default_grade),
                    title=essay.get('title', ''),
                    enable_verification=False
                )
                results.append({
                    'index': i,
                    'success': True,
                    'result': result,
                    'title': essay.get('title', f'作文{i+1}')
                })
            else:
                results.append({
                    'index': i,
                    'success': True,
                    'mock': True,
                    'title': essay.get('title', f'作文{i+1}')
                })
        except Exception as e:
            results.append({
                'index': i,
                'success': False,
                'error': str(e),
                'title': essay.get('title', f'作文{i+1}')
            })
        
        batch_tasks[task_id]['progress'] = i + 1
        batch_tasks[task_id]['results'] = results
        time.sleep(0.1)
    
    batch_tasks[task_id]['status'] = 'completed'
    batch_tasks[task_id]['completed_at'] = time.time()


class Handler(BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):
        print(f"[{self.log_date_time_string()}] {args[0]}")
    
    def send_json(self, data, status=200):
        body = json.dumps(data, ensure_ascii=False).encode('utf-8')
        self.send_response(status)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.send_header('Content-Length', len(body))
        self.end_headers()
        self.wfile.write(body)
    
    def do_OPTIONS(self):
        self.send_response(200)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.end_headers()
    
    def do_GET(self):
        if self.path == '/':
            self.serve_file('web/index.html', 'text/html')
        elif self.path.startswith('/detail.html'):
            self.serve_file('web/detail.html', 'text/html')
        elif self.path == '/style.css':
            self.serve_file('web/style.css', 'text/css')
        elif self.path == '/app.js':
            self.serve_file('web/app.js', 'application/javascript')
        elif self.path == '/api/status':
            self.send_json({
                'ocr_available': OCR_OK,
                'corrector_available': AI_OK,
                'preprocess_available': PREPROCESS_OK,
                'version': '3.0-fixed'
            })
        else:
            self.send_error(404)
    
    def do_POST(self):
        if self.path == '/api/ocr':
            self.handle_ocr()
        elif self.path == '/api/correct/v2':
            self.handle_correct_v2()
        elif self.path == '/api/batch/start':
            self.handle_batch_start()
        elif self.path == '/api/batch/status':
            self.handle_batch_status()
        else:
            self.send_error(404)
    
    def serve_file(self, path, ctype):
        try:
            file_path = os.path.join(os.path.dirname(__file__), path)
            with open(file_path, 'rb') as f:
                data = f.read()
            self.send_response(200)
            self.send_header('Content-Type', ctype)
            self.end_headers()
            self.wfile.write(data)
        except:
            self.send_error(404)
    
    def parse_multipart(self, content_type, content_length):
        if 'boundary=' not in content_type:
            return None
        boundary = content_type.split('boundary=')[1].split(';')[0].strip().strip('"')
        data = self.rfile.read(content_length)
        parts = data.split(('--' + boundary).encode())
        for part in parts:
            part = part.strip()
            if not part or part == b'--':
                continue
            if b'\r\n\r\n' in part:
                headers_bytes, content = part.split(b'\r\n\r\n', 1)
                headers = headers_bytes.decode('utf-8', errors='ignore')
                if 'Content-Disposition' in headers and 'filename=' in headers:
                    if 'name="image"' in headers or 'name="file"' in headers:
                        return content.rstrip(b'\r\n')
        return None
    
    def handle_ocr(self):
        try:
            content_type = self.headers.get('Content-Type', '')
            content_length = int(self.headers.get('Content-Length', 0))
            
            if 'multipart/form-data' in content_type:
                image_data = self.parse_multipart(content_type, content_length)
                if image_data is None:
                    self.send_json({'success': False, 'error': '未找到图片文件'})
                    return
            else:
                image_data = self.rfile.read(content_length)
            
            if not image_data:
                self.send_json({'success': False, 'error': '图片数据为空'})
                return
            
            with tempfile.NamedTemporaryFile(suffix='.png', delete=False) as tmp:
                tmp.write(image_data)
                temp_path = tmp.name
            
            print(f"[*] OCR: {len(image_data)} bytes")
            
            process_path = temp_path
            if PREPROCESS_OK:
                try:
                    process_path = ImagePreprocessor.preprocess(temp_path)
                    print("[OK] 图像预处理完成")
                except Exception as e:
                    print(f"[!] 预处理失败，使用原图: {e}")
            
            if OCR_OK and ocr:
                text, details = ocr.recognize_image(process_path)
                os.unlink(temp_path)
                if process_path != temp_path and os.path.exists(process_path):
                    os.unlink(process_path)
                print(f"[OK] OCR识别: {len(text)} 字符")
                self.send_json({'success': True, 'text': text, 'engine': 'baidu', 'preprocessed': PREPROCESS_OK})
            else:
                os.unlink(temp_path)
                self.send_json({'success': True, 'text': '在家里我是爸爸妈妈的小皇帝...', 'mock': True})
        except Exception as e:
            print(f"[ERROR] OCR: {e}")
            self.send_json({'success': False, 'error': str(e)})
    
    def handle_correct_v2(self):
        try:
            length = int(self.headers.get('Content-Length', 0))
            body = json.loads(self.rfile.read(length))
            content = body.get('content', '')
            grade = body.get('grade', '初中')
            essay_type = body.get('type', '记叙文')
            title = body.get('title', '')
            
            print(f"[*] 批改: {grade} {essay_type} {len(content)}字")
            
            if AI_OK and corrector:
                result = corrector.correct(content=content, essay_type=essay_type, grade=grade, title=title, enable_verification=False)
                print(f"[OK] 批改完成: {result.get('total_score', 0)}分")
                self.send_json({'success': True, 'result': result})
            else:
                self.send_json({'success': True, 'result': {'total_score': 85, 'level': '良好', 'overall_comment': '模拟批改结果', 'dimensions': {'content': {'score': 25, 'max_score': 30, 'comment': '主题明确'}, 'structure': {'score': 21, 'max_score': 25, 'comment': '结构完整'}, 'language': {'score': 21, 'max_score': 25, 'comment': '语言流畅'}, 'writing': {'score': 16, 'max_score': 20, 'comment': '书写工整'}}}, 'mock': True})
        except Exception as e:
            print(f"[ERROR] 批改: {e}")
            import traceback
            traceback.print_exc()
            self.send_json({'success': False, 'error': str(e)})
    
    def handle_batch_start(self):
        try:
            length = int(self.headers.get('Content-Length', 0))
            body = json.loads(self.rfile.read(length))
            essays = body.get('essays', [])
            default_grade = body.get('grade', '初中')
            default_type = body.get('type', '记叙文')
            
            if not essays:
                self.send_json({'success': False, 'error': '没有作文需要批改'})
                return
            
            task_id = str(uuid.uuid4())[:8]
            batch_tasks[task_id] = {'id': task_id, 'status': 'running', 'total': len(essays), 'progress': 0, 'results': [], 'created_at': time.time()}
            batch_executor.submit(process_batch_task, task_id, essays, default_grade, default_type)
            
            print(f"[*] 批量任务启动: {task_id}, 共{len(essays)}篇")
            self.send_json({'success': True, 'task_id': task_id, 'total': len(essays), 'message': '任务已启动'})
        except Exception as e:
            print(f"[ERROR] 批量启动: {e}")
            self.send_json({'success': False, 'error': str(e)})
    
    def handle_batch_status(self):
        try:
            length = int(self.headers.get('Content-Length', 0))
            body = json.loads(self.rfile.read(length))
            task_id = body.get('task_id')
            
            if not task_id or task_id not in batch_tasks:
                self.send_json({'success': False, 'error': '任务不存在'})
                return
            
            task = batch_tasks[task_id]
            self.send_json({'success': True, 'task': {'id': task['id'], 'status': task['status'], 'total': task['total'], 'progress': task['progress'], 'percent': round(task['progress'] / task['total'] * 100, 1), 'results': task['results']}})
        except Exception as e:
            print(f"[ERROR] 查询状态: {e}")
            self.send_json({'success': False, 'error': str(e)})


print("服务器启动中...")
print("访问: http://localhost:8080")
print("按 Ctrl+C 停止")
print()

server = HTTPServer(('0.0.0.0', 8080), Handler)
server.serve_forever()
