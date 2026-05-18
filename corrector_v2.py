"""
AI作文批改模块 V2 - 精细化批改
优化点：
1. Few-shot 示例引导
2. 按年级/文体细分评分标准
3. 多轮验证机制
4. 细粒度错误定位
"""
import json
import re
from typing import Dict, Optional, List
from dataclasses import dataclass

# 尝试导入openai
try:
    from openai import OpenAI
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False
    print("警告: openai模块未安装，将使用模拟模式")

from config import KIMI_API_KEY, KIMI_API_BASE, KIMI_MODEL


@dataclass
class GradeStandard:
    """年级评分标准"""
    grade_name: str
    content_weight: int
    structure_weight: int
    language_weight: int
    writing_weight: int
    content_criteria: List[str]
    structure_criteria: List[str]
    language_criteria: List[str]
    writing_criteria: List[str]
    word_count_range: tuple  # (min, max)


# 各年级评分标准
GRADE_STANDARDS = {
    "小学": GradeStandard(
        grade_name="小学（3-6年级）",
        content_weight=30,
        structure_weight=25,
        language_weight=25,
        writing_weight=20,
        content_criteria=[
            "主题明确，能围绕一个中心意思写",
            "内容具体，有真情实感",
            "材料选择符合小学生生活实际",
            "能写出自己的见闻和感受"
        ],
        structure_criteria=[
            "段落分明，层次清楚",
            "开头自然，能引出下文",
            "结尾完整，能总结全文",
            "过渡自然，连接顺畅"
        ],
        language_criteria=[
            "语句通顺，无病句",
            "用词准确，能使用学过的词语",
            "能运用比喻、拟人等简单修辞",
            "对话描写符合人物身份"
        ],
        writing_criteria=[
            "标点符号使用正确",
            "字迹工整，卷面整洁",
            "格式规范（分段、首行缩进）",
            "错别字少（每100字不超过2个）"
        ],
        word_count_range=(300, 600)
    ),
    "初中": GradeStandard(
        grade_name="初中（7-9年级）",
        content_weight=30,
        structure_weight=25,
        language_weight=25,
        writing_weight=20,
        content_criteria=[
            "立意明确，有积极健康的思想感情",
            "选材得当，能支撑中心论点",
            "内容充实，有细节描写",
            "有自己的思考和认识"
        ],
        structure_criteria=[
            "结构完整，详略得当",
            "开头能吸引读者，引出主题",
            "结尾有力，能升华主题",
            "段落之间逻辑关系清晰"
        ],
        language_criteria=[
            "语言流畅，表达准确",
            "词汇丰富，能运用成语和典故",
            "修辞手法多样（排比、设问等）",
            "叙述、描写、议论、抒情运用得当"
        ],
        writing_criteria=[
            "标点使用规范，能运用多种标点",
            "书写工整，卷面整洁",
            "格式正确，标题、分段规范",
            "无错别字"
        ],
        word_count_range=(600, 1000)
    ),
    "高中": GradeStandard(
        grade_name="高中",
        content_weight=35,
        structure_weight=25,
        language_weight=25,
        writing_weight=15,
        content_criteria=[
            "立意深刻，有独到见解",
            "选材精当，典型性强",
            "内容充实，思想健康",
            "能体现思辨能力和批判思维"
        ],
        structure_criteria=[
            "结构严谨，构思精巧",
            "开头新颖，引人入胜",
            "结尾含蓄或有力，余味悠长",
            "行文波澜起伏，有节奏感"
        ],
        language_criteria=[
            "语言精练，有文采",
            "词汇丰富，用词精准",
            "修辞巧妙，富有表现力",
            "句式灵活，长短结合"
        ],
        writing_criteria=[
            "标点运用准确且有表现力",
            "书写规范，卷面美观",
            "格式符合文体要求",
            "无错别字和语病"
        ],
        word_count_range=(800, 1200)
    )
}


# Few-shot 评分示例
FEW_SHOT_EXAMPLES = """
【评分示例1 - 小学记叙文 优秀（90分）】
作文片段：
"那次运动会，我参加了800米长跑。发令枪响后，我冲了出去。跑到第二圈时，我的腿像灌了铅一样沉重，真想放弃。这时，我听见同学们在喊：'小明，加油！'我咬紧牙关，坚持跑到了终点。虽然只得了第五名，但我战胜了自己。"

评分分析：
- 内容（28/30）：主题明确（坚持），有真情实感，选材真实
- 结构（23/25）：起因-经过-结果完整，有细节（腿像灌了铅）
- 语言（23/25）：语句通顺，有比喻修辞，对话简洁
- 书写（18/20）：假设标点正确，错别字少
总分：92分，等级：优秀

【评分示例2 - 初中议论文 良好（80分）】
作文片段：
"失败是成功之母。爱迪生发明电灯，失败了上千次才成功。这说明只有不断尝试，才能成功。我们在学习中也要这样，不怕失败。"

评分分析：
- 内容（24/30）：论点明确，但论据单一，缺乏深入分析
- 结构（22/25）：提出论点-举例论证-总结，结构完整但过渡生硬
- 语言（21/25）：语言通顺，但文采一般，修辞较少
- 书写（17/20）：假设标点基本正确
总分：84分，等级：良好
问题：论据不够丰富，论证不够深入，语言较平淡

【评分示例3 - 高中散文 待提高（65分）】
作文片段：
"青春是美好的。我们应该珍惜青春。青春一去不复返。所以我们要努力学习，不要虚度光阴。"

评分分析：
- 内容（20/35）：主题正确但空泛，缺乏具体内容支撑，无病呻吟
- 结构（18/25）：结构松散，段落之间缺乏逻辑联系
- 语言（16/25）：语言平淡，重复啰嗦（青春出现4次），无修辞
- 书写（12/15）：假设基本正确
总分：66分，等级：待提高
问题：内容空洞，缺乏细节描写，语言贫乏，结构松散
"""


# 文体特定评价维度
ESSAY_TYPE_DIMENSIONS = {
    "记叙文": {
        "focus": "记叙要素、情节发展、细节描写",
        "key_points": ["时间地点人物交代清楚", "情节完整有起伏", "细节描写生动", "情感真挚自然"],
        "common_issues": ["流水账", "缺乏细节", "情感虚假", "首尾不呼应"]
    },
    "议论文": {
        "focus": "论点、论据、论证",
        "key_points": ["论点明确", "论据充分典型", "论证逻辑严密", "辩证分析到位"],
        "common_issues": ["论点模糊", "论据陈旧", "论证片面", "以叙代议"]
    },
    "说明文": {
        "focus": "说明对象、说明顺序、说明方法",
        "key_points": ["说明对象特征鲜明", "说明顺序合理", "说明方法多样", "语言准确简明"],
        "common_issues": ["特征不突出", "顺序混乱", "方法单一", "语言啰嗦"]
    },
    "散文": {
        "focus": "形散神聚、意境、语言",
        "key_points": ["形散神不散", "意境优美", "情感真挚", "语言富有文采"],
        "common_issues": ["神散", "无病呻吟", "堆砌辞藻", "缺乏真情实感"]
    },
    "应用文": {
        "focus": "格式、内容、语言",
        "key_points": ["格式规范", "内容实用", "语言得体", "对象明确"],
        "common_issues": ["格式错误", "内容空洞", "语言不当", "对象不清"]
    }
}


def build_correction_prompt(content: str, essay_type: str, grade: str, title: str = "") -> str:
    """
    构建精细化批改Prompt
    
    Args:
        content: 作文内容
        essay_type: 作文类型
        grade: 年级（小学/初中/高中）
        title: 作文标题
    """
    standard = GRADE_STANDARDS.get(grade, GRADE_STANDARDS["初中"])
    type_info = ESSAY_TYPE_DIMENSIONS.get(essay_type, ESSAY_TYPE_DIMENSIONS["记叙文"])
    
    prompt = f"""你是一位有20年教龄的资深语文特级教师，专门从事{standard.grade_name}作文教学与评分工作。

【评分任务】
请对以下{standard.grade_name}的{essay_type}进行专业批改评分。

【作文信息】
- 标题：{title if title else "无标题"}
- 类型：{essay_type}
- 年级：{standard.grade_name}
- 字数：{len(content)}字

【{standard.grade_name}评分标准】

1. 内容（{standard.content_weight}分）
评分要点：
{chr(10).join(['  - ' + c for c in standard.content_criteria])}

2. 结构（{standard.structure_weight}分）
评分要点：
{chr(10).join(['  - ' + c for c in standard.structure_criteria])}

3. 语言（{standard.language_weight}分）
评分要点：
{chr(10).join(['  - ' + c for c in standard.language_criteria])}

4. 书写（{standard.writing_weight}分）
评分要点：
{chr(10).join(['  - ' + c for c in standard.writing_criteria])}

【{essay_type}专项要求】
评价重点：{type_info['focus']}
关键要素：
{chr(10).join(['  - ' + p for p in type_info['key_points']])}
常见问题：
{chr(10).join(['  - ' + i for i in type_info['common_issues']])}

{FEW_SHOT_EXAMPLES}

【待批改作文】
{content}

【字数要求】
{standard.grade_name}作文字数应在{standard.word_count_range[0]}-{standard.word_count_range[1]}字之间。
本文{len(content)}字，{'符合要求' if standard.word_count_range[0] <= len(content) <= standard.word_count_range[1]*1.2 else '偏离要求（扣分：' + str(int(abs(len(content) - (standard.word_count_range[0]+standard.word_count_range[1])/2) / 50)) + '分）'}。

【输出格式】
请严格按照以下JSON格式返回，确保JSON格式正确：

{{
    "total_score": <总分0-100的整数>,
    "level": "<优秀|良好|合格|待提高>",
    "level_description": "<该等级的具体含义>",
    "dimensions": {{
        "content": {{
            "score": <分数>,
            "max_score": {standard.content_weight},
            "comment": "<详细评价，指出优点和不足>",
            "key_findings": ["<发现1>", "<发现2>"],
            "improvement_suggestions": ["<建议1>", "<建议2>"]
        }},
        "structure": {{
            "score": <分数>,
            "max_score": {standard.structure_weight},
            "comment": "<详细评价>",
            "key_findings": ["<发现1>", "<发现2>"],
            "improvement_suggestions": ["<建议1>", "<建议2>"]
        }},
        "language": {{
            "score": <分数>,
            "max_score": {standard.language_weight},
            "comment": "<详细评价>",
            "key_findings": ["<发现1>", "<发现2>"],
            "improvement_suggestions": ["<建议1>", "<建议2>"]
        }},
        "writing": {{
            "score": <分数>,
            "max_score": {standard.writing_weight},
            "comment": "<详细评价>",
            "key_findings": ["<发现1>", "<发现2>"],
            "improvement_suggestions": ["<建议1>", "<建议2>"]
        }}
    }},
    "detailed_errors": [
        {{
            "type": "spelling|grammar|punctuation|expression",
            "location": "<在文中的大致位置，如'第三段第二句'>",
            "original": "<错误原文>",
            "suggestion": "<修改建议>",
            "explanation": "<错误原因说明>",
            "severity": "minor|moderate|major"
        }}
    ],
    "overall_comment": "<总体评价300字左右，包含：1.总体印象 2.主要优点 3.主要不足 4.努力方向>",
    "highlights": ["<文章亮点1>", "<文章亮点2>", "<文章亮点3>"],
    "suggestions": ["<具体改进建议1>", "<具体改进建议2>", "<具体改进建议3>"],
    "reference_improvements": {{
        "weak_sentences": [
            {{
                "original": "<原文弱句>",
                "improved": "<改进写法>",
                "reason": "<改进原因>"
            }}
        ],
        "polished_version": "<润色后的完整作文，保持原文主题，优化语言表达，修正错误>"
    }},
    "score_justification": "<分数依据说明，为什么给这个分数>"
}}

【评分原则】
1. 严格按{standard.grade_name}标准评分，不要按成人标准
2. 评分要有依据，参考评分示例中的评分逻辑
3. 既要指出问题，也要肯定优点，以保护写作积极性
4. 改进建议要具体可行，避免空泛说教
5. 总分必须是整数，各维度分数之和应等于总分
6. 确保JSON格式完全正确，可以被Python json.loads解析"""
    
    return prompt


def build_verification_prompt(original_result: Dict, content: str, grade: str) -> str:
    """
    构建验证Prompt，检查评分一致性
    
    Args:
        original_result: 第一次批改结果
        content: 作文内容
        grade: 年级
    """
    return f"""你是一位作文评分审核专家。请对以下评分结果进行审核，检查评分是否合理、一致。

【作文内容】
{content[:500]}...

【原评分结果】
总分：{original_result.get('total_score', 'N/A')}
等级：{original_result.get('level', 'N/A')}
各维度：
- 内容：{original_result.get('dimensions', {}).get('content', {}).get('score', 'N/A')}/{original_result.get('dimensions', {}).get('content', {}).get('max_score', 'N/A')}
- 结构：{original_result.get('dimensions', {}).get('structure', {}).get('score', 'N/A')}/{original_result.get('dimensions', {}).get('structure', {}).get('max_score', 'N/A')}
- 语言：{original_result.get('dimensions', {}).get('language', {}).get('score', 'N/A')}/{original_result.get('dimensions', {}).get('language', {}).get('max_score', 'N/A')}
- 书写：{original_result.get('dimensions', {}).get('writing', {}).get('score', 'N/A')}/{original_result.get('dimensions', {}).get('writing', {}).get('max_score', 'N/A')}

【审核任务】
1. 检查总分与各维度分数之和是否一致
2. 检查评分是否符合{grade}作文标准
3. 检查评语是否与分数匹配（不要出现高分低评或低分高评）
4. 检查是否有遗漏的优点或问题

【输出格式】
{{
    "is_consistent": <true|false>,
    "issues": ["<发现的问题1>", "<发现的问题2>"],
    "recommended_adjustments": {{
        "total_score": <建议调整后的分数>,
        "level": "<建议的等级>",
        "adjustment_reason": "<调整原因>"
    }},
    "final_result": <如果一致直接返回原结果，如果有调整返回调整后的完整结果>
}}

请确保final_result包含完整的批改结果JSON。"""


class EssayCorrectorV2:
    """作文批改器 V2 - 精细化批改"""
    
    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or KIMI_API_KEY
        self.client = None
        self._init_client()
    
    def _init_client(self):
        """初始化Kimi客户端"""
        if not OPENAI_AVAILABLE:
            print("OpenAI模块不可用，使用模拟模式")
            return
        
        if not self.api_key:
            print("警告: 未设置Kimi API Key，使用模拟模式")
            return
        
        try:
            self.client = OpenAI(
                api_key=self.api_key,
                base_url=KIMI_API_BASE
            )
            print("✅ Kimi客户端初始化成功")
        except Exception as e:
            print(f"❌ Kimi客户端初始化失败: {e}")
            self.client = None
    
    def correct(self, content: str, essay_type: str = "记叙文", 
                grade: str = "初中", title: str = "",
                enable_verification: bool = True) -> Dict:
        """
        批改作文（V2版本）
        
        Args:
            content: 作文内容
            essay_type: 作文类型
            grade: 年级（小学/初中/高中）
            title: 作文标题
            enable_verification: 是否启用验证
            
        Returns:
            批改结果
        """
        if not self.client:
            print("⚠️ 使用模拟批改模式（未配置API）")
            return self._mock_result()
        
        try:
            # 第一步：构建精细化Prompt并批改
            print(f"📝 开始批改 ({grade} {essay_type}, {len(content)}字)...")
            prompt = build_correction_prompt(content, essay_type, grade, title)
            
            response = self.client.chat.completions.create(
                model=KIMI_MODEL,
                messages=[
                    {
                        "role": "system", 
                        "content": "你是一位资深的中文作文批改老师，批改风格专业、客观、细致。严格按照评分标准打分，给出具体、有依据的评价。"
                    },
                    {"role": "user", "content": prompt}
                ],
                temperature=0.3,  # 降低温度以获得更稳定的评分
                max_tokens=4000
            )
            
            result_text = response.choices[0].message.content
            result = self._parse_result(result_text)
            
            # 第二步：验证评分一致性（可选）
            if enable_verification and result.get('total_score', 0) > 0:
                print("🔍 进行评分一致性验证...")
                result = self._verify_correction(result, content, grade)
            
            print(f"✅ 批改完成！总分: {result.get('total_score', 0)}分")
            return result
            
        except Exception as e:
            print(f"❌ 批改失败: {e}")
            return self._mock_result()
    
    def _verify_correction(self, original_result: Dict, content: str, grade: str) -> Dict:
        """验证批改结果的一致性"""
        try:
            verify_prompt = build_verification_prompt(original_result, content, grade)
            
            response = self.client.chat.completions.create(
                model=KIMI_MODEL,
                messages=[
                    {"role": "system", "content": "你是一位作文评分审核专家，严格检查评分的合理性。"},
                    {"role": "user", "content": verify_prompt}
                ],
                temperature=0.2,
                max_tokens=3000
            )
            
            verify_text = response.choices[0].message.content
            verify_result = self._parse_result(verify_text)
            
            # 如果验证通过且没有调整，返回原结果
            if verify_result.get('is_consistent', False):
                print("✅ 评分一致性检查通过")
                return original_result
            
            # 如果有调整建议，使用调整后的结果
            final = verify_result.get('final_result')
            if final and isinstance(final, dict) and final.get('total_score'):
                print(f"⚠️ 评分已调整: {original_result.get('total_score')} → {final.get('total_score')}")
                print(f"调整原因: {verify_result.get('recommended_adjustments', {}).get('adjustment_reason', '')}")
                return final
            
            return original_result
            
        except Exception as e:
            print(f"⚠️ 验证过程出错，使用原结果: {e}")
            return original_result
    
    def _parse_result(self, text: str) -> Dict:
        """解析API返回的结果"""
        # 尝试直接解析JSON
        try:
            return json.loads(text)
        except json.JSONDecodeError:
            pass
        
        # 尝试从Markdown代码块中提取
        json_match = re.search(r'```(?:json)?\s*([\s\S]*?)```', text)
        if json_match:
            try:
                return json.loads(json_match.group(1).strip())
            except json.JSONDecodeError:
                pass
        
        # 尝试提取花括号内容
        brace_match = re.search(r'\{[\s\S]*\}', text)
        if brace_match:
            try:
                return json.loads(brace_match.group(0))
            except json.JSONDecodeError:
                pass
        
        # 解析失败
        print("⚠️ 无法解析JSON结果")
        return {
            "raw_response": text,
            "total_score": 0,
            "level": "解析失败",
            "overall_comment": "API返回结果解析失败，请查看原始响应"
        }
    
    def _mock_result(self) -> Dict:
        """模拟批改结果（用于测试）"""
        return {
            "total_score": 82,
            "level": "良好",
            "level_description": "达到课程标准要求，有较好的写作基础",
            "dimensions": {
                "content": {
                    "score": 25,
                    "max_score": 30,
                    "comment": "主题明确，选材恰当，有真情实感",
                    "key_findings": ["主题积极向上", "选材贴近生活"],
                    "improvement_suggestions": ["可以挖掘更深层次的立意"]
                },
                "structure": {
                    "score": 21,
                    "max_score": 25,
                    "comment": "结构完整，层次清晰",
                    "key_findings": ["首尾呼应", "段落分明"],
                    "improvement_suggestions": ["过渡可以更自然"]
                },
                "language": {
                    "score": 20,
                    "max_score": 25,
                    "comment": "语言通顺，表达准确",
                    "key_findings": ["语句通顺", "用词恰当"],
                    "improvement_suggestions": ["增加修辞手法使用"]
                },
                "writing": {
                    "score": 16,
                    "max_score": 20,
                    "comment": "书写工整，标点基本正确",
                    "key_findings": ["格式规范"],
                    "improvement_suggestions": ["注意个别标点使用"]
                }
            },
            "detailed_errors": [],
            "overall_comment": "这是一篇达到课程标准要求的作文。主题明确，结构完整，语言通顺。在立意深度和语言文采方面还有提升空间。",
            "highlights": ["主题明确", "结构完整", "情感真挚"],
            "suggestions": ["深化立意", "丰富修辞", "注意过渡"],
            "reference_improvements": {
                "weak_sentences": [],
                "polished_version": ""
            },
            "score_justification": "基于初中作文评分标准，各项得分均有依据"
        }


def test_corrector_v2():
    """测试批改功能V2"""
    corrector = EssayCorrectorV2()
    
    test_content = """难忘的第一次

人生中有许多第一次：第一次做饭、第一次骑自行车、第一次独自在家……但最让我难忘的，是第一次参加演讲比赛。

那是五年级的时候，班主任选我代表班级参加学校的演讲比赛。接到任务的那一刻，我既兴奋又紧张——兴奋的是老师信任我，紧张的是我从来没有在那么多人面前演讲过。

为了准备这次比赛，我付出了很多努力。每天放学回家，我都会对着镜子练习，注意自己的表情和手势。妈妈也帮我修改演讲稿，让内容更加生动感人；爸爸则充当我的观众，给我提出改进意见。

比赛那天终于到来了。站在后台，听着前面选手的精彩演讲，我的心怦怦直跳，手心都出汗了。轮到我上台时，我的腿都有些发软。但是，当我看到台下老师和同学们鼓励的目光时，我深吸一口气，开始了我的演讲。

刚开始，我的声音有些颤抖，但渐渐地，我沉浸在了自己的故事里。我讲到了准备过程中的辛苦，讲到了父母的支持，也讲到了自己对勇气的理解。当我结束演讲，鞠躬致谢时，台下响起了热烈的掌声。

虽然最后我只获得了三等奖，但这次的收获远不止一个奖项。我学会了如何面对恐惧，如何在压力下保持冷静；更重要的是，我明白了只要努力，就没有做不到的事情。

这次演讲比赛，成为了我成长道路上一个重要的里程碑。它让我相信：勇敢迈出第一步，成功就在不远处。"""
    
    result = corrector.correct(
        content=test_content,
        essay_type="记叙文",
        grade="初中",
        title="难忘的第一次",
        enable_verification=True
    )
    
    print("\n" + "="*60)
    print("批改结果:")
    print("="*60)
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    test_corrector_v2()
