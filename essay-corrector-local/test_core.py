"""
核心功能测试 - 不依赖GUI
"""
import sys
import os

# 修复Windows编码问题
if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

# 测试配置模块
print("=" * 60)
print("测试1: 配置模块")
print("=" * 60)
try:
    from config import CORRECTION_PROMPT, KIMI_MODEL
    print("[OK] 配置模块加载成功")
    print(f"  - 使用模型: {KIMI_MODEL}")
    print(f"  - Prompt长度: {len(CORRECTION_PROMPT)} 字符")
except Exception as e:
    print(f"[FAIL] 配置模块加载失败: {e}")
    sys.exit(1)

# 测试OCR模块
print("\n" + "=" * 60)
print("测试2: OCR模块")
print("=" * 60)
try:
    from ocr_module import EssayOCR
    
    ocr = EssayOCR()
    print(f"[OK] OCR模块初始化成功")
    print(f"  - 引擎状态: {'可用' if ocr.is_available() else '不可用（模拟模式）'}")
    print(f"  - 使用引擎: {ocr.engine or 'None'}")
    
    # 测试模拟识别
    text, details = ocr.recognize_image("test.jpg")
    print(f"[OK] 模拟识别成功")
    print(f"  - 识别文本长度: {len(text)} 字符")
    print(f"  - 文本预览: {text[:100]}...")
    
except Exception as e:
    print(f"[FAIL] OCR模块测试失败: {e}")
    import traceback
    traceback.print_exc()

# 测试批改模块（模拟模式）
print("\n" + "=" * 60)
print("测试3: 批改模块（模拟模式）")
print("=" * 60)
try:
    from corrector import EssayCorrector
    
    # 不传入API Key，使用模拟模式
    corrector = EssayCorrector(api_key="")
    print("[OK] 批改器初始化成功（模拟模式）")
    
    # 测试模拟批改
    test_content = """难忘的第一次

人生中有许多第一次，第一次做饭、第一次骑自行车、第一次独自在家……但最让我难忘的，是第一次参加演讲比赛。

那是五年级的时候，班主任选我代表班级参加学校的演讲比赛。"""
    
    result = corrector.correct(test_content, "记叙文")
    print("[OK] 模拟批改完成")
    print(f"  - 总分: {result.get('total_score', 0)}")
    print(f"  - 等级: {result.get('level', '未知')}")
    print(f"  - 亮点数: {len(result.get('highlights', []))}")
    print(f"  - 建议数: {len(result.get('suggestions', []))}")
    
    # 测试格式化输出
    formatted = corrector.format_result(result)
    print("\n格式化输出预览:")
    print("-" * 40)
    print(formatted[:800])
    print("...")
    
except Exception as e:
    print(f"[FAIL] 批改模块测试失败: {e}")
    import traceback
    traceback.print_exc()

# 测试Prompt生成
print("\n" + "=" * 60)
print("测试4: Prompt生成")
print("=" * 60)
try:
    from config import CORRECTION_PROMPT
    
    test_content = "这是一篇测试作文。"
    essay_type = "记叙文"
    
    prompt = CORRECTION_PROMPT.format(
        essay_type=essay_type,
        content=test_content
    )
    
    print("[OK] Prompt生成成功")
    print(f"  - Prompt长度: {len(prompt)} 字符")
    print(f"  - 包含JSON格式说明: {'JSON' in prompt}")
    print(f"  - 包含润色要求: {'润色' in prompt}")
    
except Exception as e:
    print(f"[FAIL] Prompt生成失败: {e}")

print("\n" + "=" * 60)
print("核心功能测试完成")
print("=" * 60)
print("\n说明:")
print("- 当前OCR使用模拟模式（未安装EasyOCR）")
print("- 当前批改使用模拟模式（未设置API Key）")
print("- 安装依赖后可以使用完整功能")
