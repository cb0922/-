#!/usr/bin/env python3
"""
测试 V2 批改系统
"""
import sys
import os

# 添加当前目录到路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

print("=" * 60)
print("AI作文批改 V2 测试")
print("=" * 60)
print()

# 测试 1: 导入模块
print("[测试 1] 导入 corrector_v2 模块...")
try:
    from corrector_v2 import EssayCorrectorV2, GRADE_STANDARDS, ESSAY_TYPE_DIMENSIONS
    print("✅ 导入成功")
except Exception as e:
    print(f"❌ 导入失败: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# 测试 2: 检查评分标准
print("\n[测试 2] 检查评分标准...")
for grade in ["小学", "初中", "高中"]:
    if grade in GRADE_STANDARDS:
        standard = GRADE_STANDARDS[grade]
        print(f"  ✅ {grade}: 内容{standard.content_weight}分, 结构{standard.structure_weight}分, 语言{standard.language_weight}分, 书写{standard.writing_weight}分")
    else:
        print(f"  ❌ {grade}: 未找到")

# 测试 3: 检查文体维度
print("\n[测试 3] 检查文体维度...")
for essay_type in ["记叙文", "议论文", "说明文", "散文", "应用文"]:
    if essay_type in ESSAY_TYPE_DIMENSIONS:
        info = ESSAY_TYPE_DIMENSIONS[essay_type]
        print(f"  ✅ {essay_type}: {info['focus']}")
    else:
        print(f"  ❌ {essay_type}: 未找到")

# 测试 4: 初始化批改器
print("\n[测试 4] 初始化批改器...")
try:
    corrector = EssayCorrectorV2()
    if corrector.client is None:
        print("⚠️  未配置 API Key，将使用模拟模式")
    else:
        print("✅ 批改器初始化成功，API 已配置")
except Exception as e:
    print(f"❌ 初始化失败: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# 测试 5: 测试作文批改（模拟模式）
print("\n[测试 5] 测试作文批改（模拟模式）...")

test_essay = """难忘的第一次

人生中有许多第一次：第一次做饭、第一次骑自行车、第一次独自在家……但最让我难忘的，是第一次参加演讲比赛。

那是五年级的时候，班主任选我代表班级参加学校的演讲比赛。接到任务的那一刻，我既兴奋又紧张——兴奋的是老师信任我，紧张的是我从来没有在那么多人面前演讲过。

为了准备这次比赛，我付出了很多努力。每天放学回家，我都会对着镜子练习，注意自己的表情和手势。妈妈也帮我修改演讲稿，让内容更加生动感人；爸爸则充当我的观众，给我提出改进意见。

比赛那天终于到来了。站在后台，听着前面选手的精彩演讲，我的心怦怦直跳，手心都出汗了。轮到我上台时，我的腿都有些发软。但是，当我看到台下老师和同学们鼓励的目光时，我深吸一口气，开始了我的演讲。

刚开始，我的声音有些颤抖，但渐渐地，我沉浸在了自己的故事里。我讲到了准备过程中的辛苦，讲到了父母的支持，也讲到了自己对勇气的理解。当我结束演讲，鞠躬致谢时，台下响起了热烈的掌声。

虽然最后我只获得了三等奖，但这次的收获远不止一个奖项。我学会了如何面对恐惧，如何在压力下保持冷静；更重要的是，我明白了只要努力，就没有做不到的事情。

这次演讲比赛，成为了我成长道路上一个重要的里程碑。它让我相信：勇敢迈出第一步，成功就在不远处。"""

try:
    result = corrector.correct(
        content=test_essay,
        essay_type="记叙文",
        grade="初中",
        title="难忘的第一次",
        enable_verification=False  # 模拟模式不需要验证
    )
    
    print(f"\n  ✅ 批改完成!")
    print(f"\n  📊 评分结果:")
    print(f"     总分: {result.get('total_score', 0)}分")
    print(f"     等级: {result.get('level', 'N/A')}")
    
    dimensions = result.get('dimensions', {})
    print(f"\n  📋 分项得分:")
    for dim_name, dim_data in dimensions.items():
        score = dim_data.get('score', 0) if isinstance(dim_data, dict) else 0
        max_score = dim_data.get('max_score', 25) if isinstance(dim_data, dict) else 25
        print(f"     {dim_name}: {score}/{max_score}分")
    
    print(f"\n  💬 总体评价:")
    comment = result.get('overall_comment', 'N/A')[:100]
    print(f"     {comment}...")
    
    highlights = result.get('highlights', [])
    if highlights:
        print(f"\n  ✨ 亮点 ({len(highlights)}个):")
        for h in highlights[:3]:
            print(f"     - {h}")
    
    suggestions = result.get('suggestions', [])
    if suggestions:
        print(f"\n  💡 建议 ({len(suggestions)}个):")
        for s in suggestions[:3]:
            print(f"     - {s}")
    
    # 检查详细评分维度
    if 'content' in dimensions and isinstance(dimensions['content'], dict):
        content_dim = dimensions['content']
        if 'key_findings' in content_dim:
            print(f"\n  📌 V2 特性检查:")
            print(f"     ✅ 包含 key_findings")
        if 'improvement_suggestions' in content_dim:
            print(f"     ✅ 包含 improvement_suggestions")
    
except Exception as e:
    print(f"\n  ❌ 批改失败: {e}")
    import traceback
    traceback.print_exc()

print("\n" + "=" * 60)
print("测试完成!")
print("=" * 60)
