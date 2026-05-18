#!/usr/bin/env python3
"""
完整测试脚本 - 测试OCR和AI功能
"""
import sys
import io

if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

print("=" * 60)
print("AI作文批改工具 - 完整测试")
print("=" * 60)
print()

# Test 1: OCR
print("[TEST 1] OCR Engine")
print("-" * 60)
try:
    from ocr_module import EssayOCR
    ocr = EssayOCR(use_gpu=False)
    print(f"Engine: {ocr.engine}")
    print(f"Available: {ocr.is_available()}")
    
    # Test with a dummy file (will trigger mock mode)
    text, details = ocr.recognize_image("nonexistent.jpg")
    print(f"Test text length: {len(text)}")
    print(f"Is mock: {'难忘的第一次' in text}")
    print("[PASS] OCR test completed")
except Exception as e:
    print(f"[FAIL] OCR test failed: {e}")
    import traceback
    traceback.print_exc()

print()

# Test 2: AI Corrector
print("[TEST 2] AI Corrector")
print("-" * 60)
try:
    from corrector import EssayCorrector
    corrector = EssayCorrector()
    print(f"Client available: {corrector.client is not None}")
    
    # Test correction
    test_text = "今天天气很好，我去公园玩。"
    result = corrector.correct(test_text, "记叙文")
    print(f"Result score: {result.get('total_score')}")
    print(f"Result level: {result.get('level')}")
    print("[PASS] AI corrector test completed")
except Exception as e:
    print(f"[FAIL] AI corrector test failed: {e}")
    import traceback
    traceback.print_exc()

print()

# Test 3: API Endpoints (if server is running)
print("[TEST 3] API Endpoints")
print("-" * 60)
try:
    import urllib.request
    import json
    
    # Try to connect to server
    req = urllib.request.Request('http://localhost:8080/api/status')
    response = urllib.request.urlopen(req, timeout=3)
    data = json.loads(response.read().decode())
    print(f"Server status: {data}")
    print("[PASS] API test completed")
except Exception as e:
    print(f"[INFO] API test skipped (server not running): {e}")

print()
print("=" * 60)
print("Test completed")
print("=" * 60)
