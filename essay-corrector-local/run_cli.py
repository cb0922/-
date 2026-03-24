"""
命令行版本 - 无需GUI，快速测试完整流程
"""
import sys
import os

# 修复Windows编码
if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

print("=" * 60)
print("AI作文批改工具 - 命令行版")
print("=" * 60)

# 导入模块
from ocr_module import EssayOCR
from corrector import EssayCorrector

# 初始化
print("\n[1/4] 初始化OCR模块...")
ocr = EssayOCR()
if ocr.is_available():
    print("  OCR引擎: 已启用")
else:
    print("  OCR引擎: 模拟模式（未安装EasyOCR）")

print("\n[2/4] 初始化批改模块...")
corrector = EssayCorrector()
if corrector.client:
    print("  AI批改: 已启用（Kimi API）")
else:
    print("  AI批改: 模拟模式（未配置API Key）")

# 模拟导入作文
print("\n[3/4] 导入作文...")
test_file = "test_essay.jpg"
if os.path.exists(test_file):
    text, details = ocr.recognize_image(test_file)
    print(f"  从图片识别: {len(text)} 字符")
else:
    text, _ = ocr.recognize_image("mock")
    print(f"  使用示例作文: {len(text)} 字符")

print("\n作文内容预览:")
print("-" * 60)
print(text[:300] + "..." if len(text) > 300 else text)
print("-" * 60)

# 开始批改
print("\n[4/4] 开始批改...")
result = corrector.correct(text, "记叙文")

# 显示结果
print("\n" + "=" * 60)
print("批改结果")
print("=" * 60)
print(f"\n综合评分: {result.get('total_score', 0)} 分")
print(f"等级评定: {result.get('level', '未知')}")

print("\n分项得分:")
dimensions = result.get('dimensions', {})
for key, name in [('content', '内容'), ('structure', '结构'), ('language', '语言'), ('writing', '书写')]:
    if key in dimensions:
        dim = dimensions[key]
        print(f"  {name}: {dim.get('score', 0)} 分 - {dim.get('comment', '')}")

print("\n总体评价:")
print(result.get('overall_comment', ''))

print("\n文章亮点:")
for i, h in enumerate(result.get('highlights', []), 1):
    print(f"  {i}. {h}")

print("\n改进建议:")
for i, s in enumerate(result.get('suggestions', []), 1):
    print(f"  {i}. {s}")

print("\n润色版本预览:")
print("-" * 60)
polished = result.get('polished_version', '')
print(polished[:400] + "..." if len(polished) > 400 else polished)
print("-" * 60)

print("\n" + "=" * 60)
print("批改完成！")
print("=" * 60)
print("\n提示:")
print("- 当前为模拟模式，展示的是示例批改结果")
print("- 配置Kimi API Key后可获得真实AI批改")
print("- 安装EasyOCR后可识别图片中的真实作文")
