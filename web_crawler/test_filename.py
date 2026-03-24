#!/usr/bin/env python3
"""
Test filename extraction - verify '赛' is preserved
"""
import sys
sys.path.insert(0, __file__.rsplit('\\', 1)[0] if '\\' in __file__ else '.')

from core.pdf_handler import PDFHandler

test_cases = [
    ("http://example.com/1.pdf", "下载", "第九届全国语文微课大赛通知", "大赛"),
    ("http://example.com/2.pdf", "第九届微课大赛.pdf", "语文报杯", "大赛"),
    ("http://example.com/3.pdf", "下载", "第25届信息素养提升实践活动", "活动"),
]

handler = PDFHandler()
print("=" * 60)
print("PDF Filename Extraction Test")
print("=" * 60)

for url, link_text, page_title, expected in test_cases:
    result = handler._extract_competition_name(url, link_text, page_title)
    has_keyword = expected in result if result else False
    
    print(f"\nInput Title: {page_title}")
    print(f"Extracted: {result}")
    print(f"Contains '{expected}': {'YES' if has_keyword else 'NO'}")
    print(f"Last 2 chars: '{result[-2:] if result else 'N/A'}'")
