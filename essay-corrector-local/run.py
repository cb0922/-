#!/usr/bin/env python3
"""
AI作文批改服务器 - 完整功能版
"""
import os
import sys
import io
import subprocess
import json
from http.server import HTTPServer, BaseHTTPRequestHandler

# Fix encoding
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

# Check Tesseract
print("[*] Checking Tesseract...")
try:
    r = subprocess.run(['tesseract', '--version'], capture_output=True, text=True, timeout=5)
    OCR_OK = r.returncode == 0
    print(f"[OK] Tesseract: {OCR_OK}")
except:
    OCR_OK = False
    print("[X] Tesseract not found")

# Check languages
print("[*] Checking languages...")
try:
    r = subprocess.run(['tesseract', '--list-langs'], capture_output=True, text=True, timeout=5)
    has_chi = 'chi_sim' in r.stdout
    print(f"[OK] chi_sim: {has_chi}")
except:
    has_chi = False
    print("[X] Cannot check languages")

OCR_OK = OCR_OK and has_chi

# Check Kimi
print("[*] Checking Kimi API...")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
try:
    from corrector import EssayCorrector
    c = EssayCorrector()
    AI_OK = c.client is not None
    print(f"[OK] Kimi: {AI_OK}")
except Exception as e:
    print(f"[X] Kimi: {e}")
    AI_OK = False
    c = None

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
    
    def handle_ocr(self):
        try:
            length = int(self.headers.get('Content-Length', 0))
            data = self.rfile.read(length)
            
            temp = 'temp.png'
            with open(temp, 'wb') as f:
                f.write(data)
            
            print(f"[*] OCR: {len(data)} bytes")
            
            if OCR_OK:
                lang = 'chi_sim+eng' if has_chi else 'eng'
                r = subprocess.run(['tesseract', temp, 'stdout', '-l', lang],
                                 capture_output=True, text=True, timeout=30)
                text = r.stdout.strip()
                os.remove(temp)
                
                if text:
                    print(f"[OK] OCR: {len(text)} chars")
                    self.send_json({'success': True, 'text': text, 'engine': 'tesseract', 'mock': False})
                else:
                    print("[!] No text recognized")
                    self.send_json({'success': True, 'text': '', 'engine': 'tesseract', 'mock': False, 'message': 'No text recognized'})
            else:
                os.remove(temp)
                self.send_json({'success': True, 'text': get_mock_text(), 'mock': True, 'message': 'OCR not available'})
        except Exception as e:
            print(f"[ERROR] OCR: {e}")
            self.send_json({'success': False, 'error': str(e)})
    
    def handle_correct(self):
        try:
            length = int(self.headers.get('Content-Length', 0))
            body = json.loads(self.rfile.read(length))
            content = body.get('content', '')
            essay_type = body.get('type', '记叙文')
            
            print(f"[*] AI: {len(content)} chars")
            
            if AI_OK and c:
                result = c.correct(content, essay_type)
                print("[OK] AI done")
                self.send_json({'success': True, 'result': result, 'mock': False})
            else:
                print("[!] AI not available, using mock")
                self.send_json({'success': True, 'result': get_mock_correction(), 'mock': True})
        except Exception as e:
            print(f"[ERROR] AI: {e}")
            import traceback
            traceback.print_exc()
            self.send_json({'success': False, 'error': str(e)})

def get_mock_text():
    return """难忘的第一次

人生中有许多第一次，第一次做饭、第一次骑自行车、第一次独自在家……但最让我难忘的，是第一次参加演讲比赛。

那是五年级的时候，班主任选我代表班级参加学校的演讲比赛。接到任务的那一刻，我既兴奋又紧张。兴奋的是老师信任我，紧张的是我从来没有在那么多人面前演讲过。

为了准备这次比赛，我付出了很多努力。每天放学回家，我都会对着镜子练习，注意自己的表情和手势。妈妈也帮我修改演讲稿，让内容更加生动感人。爸爸则充当我的观众，给我提出改进意见。

比赛那天终于到来了。站在后台，听着前面选手的精彩演讲，我的心怦怦直跳，手心都出汗了。轮到我上台时，我的腿都有些发软。但是，当我看到台下老师和同学们鼓励的目光时，我深吸一口气，开始了我的演讲。

刚开始，我的声音有些颤抖，但渐渐地，我沉浸在了自己的故事里。我讲到了准备过程中的辛苦，讲到了父母的支持，也讲到了自己对勇气的理解。当我结束演讲，鞠躬致谢时，台下响起了热烈的掌声。

虽然最后我只获得了三等奖，但这次的收获远不止一个奖项。我学会了如何面对恐惧，如何在压力下保持冷静，更重要的是，我明白了只要努力，就没有做不到的事情。

这次演讲比赛，成为了我成长道路上一个重要的里程碑。它让我相信，勇敢迈出第一步，成功就在不远处。"""

def get_mock_correction():
    return {
        "total_score": 85,
        "level": "良好",
        "dimensions": {
            "content": {"score": 26, "comment": "主题明确，选材恰当"},
            "structure": {"score": 22, "comment": "层次清晰"},
            "language": {"score": 21, "comment": "语言流畅"},
            "writing": {"score": 16, "comment": "标点正确"}
        },
        "overall_comment": "这是一篇不错的作文。",
        "highlights": ["开头好", "细节生动"],
        "suggestions": ["增加描写", "注意修辞"],
        "polished_version": "（润色版本）"
    }

print("=" * 50)
print("Server: http://localhost:8080")
print("=" * 50)
print()

server = HTTPServer(('localhost', 8080), Handler)
print("Press Ctrl+C to stop")
server.serve_forever()
