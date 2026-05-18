#!/usr/bin/env python3
"""
AI作文批改工具 - Flask服务器
强制真实OCR版本
"""
import os
import sys
import io
import subprocess
from pathlib import Path
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from PIL import Image

# Fix Windows encoding
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

# Initialize Flask app
app = Flask(__name__, static_folder='web', static_url_path='')
CORS(app)

# Check Tesseract directly
print("[*] Checking Tesseract...")
try:
    result = subprocess.run(['tesseract', '--version'], 
                          capture_output=True, text=True, timeout=5)
    TESSERACT_AVAILABLE = result.returncode == 0
    print(f"[OK] Tesseract: {TESSERACT_AVAILABLE}")
    if TESSERACT_AVAILABLE:
        print(result.stdout.split('\n')[0])
except Exception as e:
    print(f"[!] Tesseract check failed: {e}")
    TESSERACT_AVAILABLE = False

# Check Kimi API
print("[*] Checking Kimi API...")
sys.path.insert(0, str(Path(__file__).parent))
try:
    from corrector import EssayCorrector
    corrector = EssayCorrector()
    AI_AVAILABLE = corrector.client is not None
    print(f"[OK] Kimi API: {AI_AVAILABLE}")
except Exception as e:
    print(f"[!] Kimi API check failed: {e}")
    AI_AVAILABLE = False
    corrector = None

print(f"\n[*] Server ready")
print(f"    OCR: {'Real (Tesseract)' if TESSERACT_AVAILABLE else 'Mock'}")
print(f"    AI: {'Real (Kimi)' if AI_AVAILABLE else 'Mock'}")
print()

@app.route('/')
def index():
    return send_from_directory('web', 'index.html')

@app.route('/api/status')
def status():
    return jsonify({
        'ocr_available': TESSERACT_AVAILABLE,
        'corrector_available': AI_AVAILABLE
    })

@app.route('/api/ocr', methods=['POST'])
def ocr():
    """OCR using real Tesseract"""
    try:
        # Save image
        if 'image' in request.files:
            file = request.files['image']
            temp_path = 'temp_ocr.png'
            file.save(temp_path)
        else:
            image_data = request.get_data()
            if not image_data:
                return jsonify({'success': False, 'error': 'No image'}), 400
            temp_path = 'temp_ocr.png'
            with open(temp_path, 'wb') as f:
                f.write(image_data)
        
        print(f"[*] Processing: {os.path.getsize(temp_path)} bytes")
        
        if TESSERACT_AVAILABLE:
            # Use real Tesseract
            try:
                result = subprocess.run(
                    ['tesseract', temp_path, 'stdout', '-l', 'chi_sim+eng'],
                    capture_output=True, text=True, timeout=30
                )
                text = result.stdout.strip()
                
                if os.path.exists(temp_path):
                    os.remove(temp_path)
                
                if text and len(text) > 10:
                    print(f"[OK] OCR: {len(text)} chars")
                    return jsonify({
                        'success': True,
                        'text': text,
                        'engine': 'tesseract',
                        'mock': False
                    })
                else:
                    print("[!] OCR: No text recognized")
                    return jsonify({
                        'success': True,
                        'text': get_mock_text(),
                        'mock': True,
                        'message': 'No text recognized in image'
                    })
            except Exception as e:
                print(f"[!] OCR error: {e}")
                if os.path.exists(temp_path):
                    os.remove(temp_path)
                return jsonify({
                    'success': True,
                    'text': get_mock_text(),
                    'mock': True,
                    'message': str(e)
                })
        else:
            # Mock mode
            if os.path.exists(temp_path):
                os.remove(temp_path)
            return jsonify({
                'success': True,
                'text': get_mock_text(),
                'mock': True,
                'message': 'Tesseract not available'
            })
            
    except Exception as e:
        print(f"[ERROR] {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/correct', methods=['POST'])
def correct():
    """AI correction"""
    try:
        data = request.get_json()
        content = data.get('content', '')
        essay_type = data.get('type', '记叙文')
        
        if not content:
            return jsonify({'success': False, 'error': 'Empty'}), 400
        
        print(f"[*] Correcting: {len(content)} chars")
        
        if AI_AVAILABLE and corrector:
            result = corrector.correct(content, essay_type)
            print("[OK] AI correction done")
            return jsonify({'success': True, 'result': result, 'mock': False})
        else:
            return jsonify({
                'success': True,
                'result': get_mock_correction(),
                'mock': True
            })
            
    except Exception as e:
        print(f"[ERROR] {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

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

if __name__ == '__main__':
    print("=" * 50)
    print("URL: http://localhost:8080")
    print("=" * 50)
    app.run(host='localhost', port=8080, debug=False)
