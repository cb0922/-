#!/usr/bin/env python3
"""
Web Server - AI Essay Correction Tool
"""
import os
import sys
import io
import json
from pathlib import Path
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse

# Fix Windows encoding
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

# Import local modules
sys.path.insert(0, str(Path(__file__).parent))

try:
    from ocr_module import EssayOCR
    from corrector import EssayCorrector
    MODULES_AVAILABLE = True
except ImportError as e:
    print(f"[WARNING] Module import failed: {e}")
    MODULES_AVAILABLE = False
    EssayOCR = None
    EssayCorrector = None

# Global instances
ocr_engine = None
corrector_engine = None

def init_engines():
    """Initialize OCR and Corrector engines"""
    global ocr_engine, corrector_engine
    
    if not MODULES_AVAILABLE:
        print("[!] Modules not available, using mock mode")
        return
    
    print("[*] Initializing engines...")
    
    try:
        ocr_engine = EssayOCR(use_gpu=False)
        if ocr_engine.is_available():
            print("[OK] OCR Engine ready (Tesseract)")
        else:
            print("[!] OCR Engine not ready (will use mock mode)")
    except Exception as e:
        print(f"[!] OCR init failed: {e}")
        ocr_engine = None
    
    try:
        corrector_engine = EssayCorrector()
        if corrector_engine.client:
            print("[OK] AI Corrector ready (Kimi API)")
        else:
            print("[!] AI Corrector not ready (will use mock mode)")
    except Exception as e:
        print(f"[!] Corrector init failed: {e}")
        corrector_engine = None

class RequestHandler(BaseHTTPRequestHandler):
    """HTTP Request Handler"""
    
    def log_message(self, format, *args):
        print(f"[{self.log_date_time_string()}] {args[0]}")
    
    def do_GET(self):
        """Handle GET requests"""
        parsed_path = urlparse(self.path)
        path = parsed_path.path
        
        # Static files
        if path == '/' or path == '/index.html':
            self.serve_file('web/index.html', 'text/html')
        elif path == '/style.css':
            self.serve_file('web/style.css', 'text/css')
        elif path == '/app.js':
            self.serve_file('web/app.js', 'application/javascript')
        elif path == '/api/status':
            self.send_json({
                'ocr_available': ocr_engine.is_available() if ocr_engine else False,
                'corrector_available': corrector_engine.client is not None if corrector_engine else False
            })
        else:
            self.send_error(404, 'Not Found')
    
    def do_POST(self):
        """Handle POST requests"""
        parsed_path = urlparse(self.path)
        path = parsed_path.path
        
        if path == '/api/ocr':
            self.handle_ocr()
        elif path == '/api/correct':
            self.handle_correct()
        else:
            self.send_error(404, 'Not Found')
    
    def serve_file(self, filepath, content_type):
        """Serve static files"""
        try:
            with open(filepath, 'rb') as f:
                content = f.read()
            self.send_response(200)
            self.send_header('Content-Type', content_type)
            self.send_header('Content-Length', len(content))
            self.end_headers()
            self.wfile.write(content)
        except FileNotFoundError:
            self.send_error(404, 'File Not Found')
        except Exception as e:
            self.send_error(500, str(e))
    
    def send_json(self, data):
        """Send JSON response"""
        content = json.dumps(data, ensure_ascii=False).encode('utf-8')
        self.send_response(200)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.send_header('Content-Length', len(content))
        self.send_header('Access-Control-Allow-Origin', '*')
        self.end_headers()
        self.wfile.write(content)
    
    def handle_ocr(self):
        """Handle OCR request"""
        try:
            content_length = int(self.headers.get('Content-Length', 0))
            body = self.rfile.read(content_length)
            
            temp_path = 'temp_upload.png'
            with open(temp_path, 'wb') as f:
                f.write(body)
            
            if ocr_engine and ocr_engine.is_available():
                print("[*] Using Tesseract OCR...")
                text, details = ocr_engine.recognize_image(temp_path)
                print(f"[OK] OCR completed: {len(text)} chars, {len(details)} regions")
                self.send_json({
                    'success': True,
                    'text': text,
                    'details': details,
                    'engine': 'tesseract'
                })
            else:
                print("[!] OCR not available, using mock")
                text, _ = ocr_engine.recognize_image(temp_path) if ocr_engine else ("", [])
                self.send_json({
                    'success': True,
                    'text': text,
                    'mock': True
                })
            
            if os.path.exists(temp_path):
                os.remove(temp_path)
                
        except Exception as e:
            print(f"[ERROR] OCR failed: {e}")
            self.send_json({'success': False, 'error': str(e)})
    
    def handle_correct(self):
        """Handle correction request"""
        try:
            content_length = int(self.headers.get('Content-Length', 0))
            body = self.rfile.read(content_length).decode('utf-8')
            data = json.loads(body)
            
            content = data.get('content', '')
            essay_type = data.get('type', 'narrative')
            
            if not content:
                self.send_json({'success': False, 'error': 'Content is empty'})
                return
            
            print(f"[*] Correcting essay, type: {essay_type}, length: {len(content)}")
            
            if corrector_engine:
                result = corrector_engine.correct(content, essay_type)
                print("[OK] Correction completed")
                self.send_json({
                    'success': True,
                    'result': result
                })
            else:
                self.send_json({
                    'success': False,
                    'error': 'Corrector not initialized'
                })
                
        except Exception as e:
            print(f"[ERROR] Correction failed: {e}")
            self.send_json({'success': False, 'error': str(e)})
    
    def do_OPTIONS(self):
        """Handle OPTIONS request (CORS preflight)"""
        self.send_response(200)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.end_headers()

def run_server(port=8080):
    """Run server"""
    init_engines()
    
    server = HTTPServer(('localhost', port), RequestHandler)
    print(f"\n{'='*60}")
    print(f"Server started: http://localhost:{port}")
    print(f"{'='*60}")
    print("Press Ctrl+C to stop server\n")
    
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nServer stopped")
        server.shutdown()

if __name__ == '__main__':
    import argparse
    
    parser = argparse.ArgumentParser(description='AI Essay Correction Web Server')
    parser.add_argument('-p', '--port', type=int, default=8080, help='Port (default: 8080)')
    args = parser.parse_args()
    
    run_server(args.port)
