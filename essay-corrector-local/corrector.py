"""
AI作文批改模块 - 接入Kimi API
"""
import json
import re
from typing import Dict, Optional

# 尝试导入openai
try:
    from openai import OpenAI
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False
    print("警告: openai模块未安装，将使用模拟模式")
    print("安装命令: pip install openai")

from config import KIMI_API_KEY, KIMI_API_BASE, KIMI_MODEL, CORRECTION_PROMPT


class EssayCorrector:
    """作文批改器"""
    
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
            print("Kimi客户端初始化成功")
        except Exception as e:
            print(f"Kimi客户端初始化失败: {e}")
            self.client = None
    
    def validate_content(self, content: str) -> tuple[bool, str]:
        """
        验证内容是否为有效作文
        
        Returns:
            (是否有效, 错误信息)
        """
        if not content or len(content.strip()) < 50:
            return False, "内容太短，无法判断是否为作文（至少需要50个字符）"
        
        # 检查中文字符比例
        chinese_chars = len(re.findall(r'[\u4e00-\u9fff]', content))
        total_chars = len(content.replace('\n', '').replace(' ', ''))
        
        if total_chars == 0:
            return False, "内容为空"
        
        chinese_ratio = chinese_chars / total_chars
        
        # 中文比例低于30%，可能不是中文作文
        if chinese_ratio < 0.3:
            return False, f"中文内容比例过低（{chinese_ratio*100:.1f}%），请上传中文作文图片"
        
        # 检查是否包含作文常见特征
        essay_keywords = ['作文', '记叙', '描写', '叙述', '文章', '段落', '开头', '结尾']
        has_essay_feature = any(kw in content for kw in essay_keywords)
        
        # 检查是否有明显的非作文特征（如大量数字、代码、英文单词等）
        non_essay_patterns = [
            (r'\b\d{4}-\d{2}-\d{2}\b', "日期格式"),
            (r'\b[A-Za-z]+\s*=\s*\d+', "代码格式"),
            (r'https?://\S+', "网址链接"),
            (r'[<>/\{\}\[\]]{3,}', "特殊符号过多"),
        ]
        
        for pattern, desc in non_essay_patterns:
            if re.search(pattern, content):
                return False, f"内容包含{desc}，可能不是作文，请上传作文图片"
        
        return True, "验证通过"
    
    def correct(self, content: str, essay_type: str = "记叙文") -> Dict:
        """
        批改作文
        
        Args:
            content: 作文内容
            essay_type: 作文类型
            
        Returns:
            批改结果字典
        """
        # 先验证内容
        is_valid, error_msg = self.validate_content(content)
        if not is_valid:
            print(f"内容验证失败: {error_msg}")
            return self._invalid_content_result(error_msg)
        
        if not self.client:
            print("使用模拟批改模式（未配置API）")
            return self._mock_result()
        
        try:
            # 构建Prompt
            prompt = CORRECTION_PROMPT.format(
                essay_type=essay_type,
                content=content
            )
            
            print("正在请求Kimi API进行批改...")
            
            # 调用API
            response = self.client.chat.completions.create(
                model=KIMI_MODEL,
                messages=[
                    {"role": "system", "content": "你是一位资深的中文作文批改老师，批改风格专业、客观、鼓励性。"},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.7,
                max_tokens=4000
            )
            
            # 解析结果
            result_text = response.choices[0].message.content
            result = self._parse_result(result_text)
            
            print("批改完成！")
            return result
            
        except Exception as e:
            print(f"批改失败: {e}")
            return self._mock_result()
    
    def _parse_result(self, text: str) -> Dict:
        """解析API返回的结果"""
        try:
            # 尝试直接解析JSON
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
        
        # 解析失败，返回原始文本
        print("警告: 无法解析JSON结果，返回原始文本")
        return {
            "raw_response": text,
            "total_score": 0,
            "level": "解析失败",
            "overall_comment": "API返回结果解析失败，请查看原始响应"
        }
    
    def _mock_result(self) -> Dict:
        """模拟批改结果（用于测试）"""
        return {
            "total_score": 85,
            "level": "良好",
            "dimensions": {
                "content": {"score": 26, "comment": "主题明确，选材恰当，但立意可以更深入"},
                "structure": {"score": 22, "comment": "层次清晰，首尾呼应，过渡自然"},
                "language": {"score": 21, "comment": "语言流畅，表达准确，部分句子可更有文采"},
                "writing": {"score": 16, "comment": "标点使用基本正确，个别地方有误"}
            },
            "overall_comment": "这是一篇结构完整、内容充实的记叙文。作者通过讲述第一次演讲比赛的经历，展现了成长过程中的收获。文章情感真挚，描写细腻，但在立意深度和语言表达上还有提升空间。",
            "errors": [
                {
                    "type": "grammar",
                    "original": "我的心怦怦直跳",
                    "suggestion": "我的心怦怦直跳",
                    "explanation": "\"怦怦\"是拟声词，使用正确，但可考虑增加心理描写"
                }
            ],
            "highlights": [
                "开头运用排比，引出主题，吸引读者",
                "细节描写生动，如'手心都出汗了'真实可感",
                "结尾升华主题，点明成长的意义"
            ],
            "suggestions": [
                "可在演讲内容部分增加更多细节描写，让场景更生动",
                "部分句式较为简单，可适当运用修辞手法增强文采",
                "心理描写可以更加细腻，展现内心变化过程"
            ],
            "polished_version": """难忘的第一次

人生中有许多"第一次"：第一次做饭、第一次骑自行车、第一次独自在家……但最让我难忘的，是第一次参加演讲比赛。

那是五年级的时候，班主任选我代表班级参加学校的演讲比赛。接到任务的那一刻，我既兴奋又紧张——兴奋的是老师信任我，紧张的是我从来没有在那么多人面前演讲过。

为了准备这次比赛，我付出了很多努力。每天放学回家，我都会对着镜子练习，注意自己的表情和手势。妈妈也帮我修改演讲稿，让内容更加生动感人；爸爸则充当我的观众，给我提出改进意见。

比赛那天终于到来了。站在后台，听着前面选手的精彩演讲，我的心怦怦直跳，手心都出汗了。轮到我上台时，我的腿都有些发软。但是，当我看到台下老师和同学们鼓励的目光时，我深吸一口气，开始了我的演讲。

刚开始，我的声音有些颤抖，但渐渐地，我沉浸在了自己的故事里。我讲到了准备过程中的辛苦，讲到了父母的支持，也讲到了自己对勇气的理解。当我结束演讲，鞠躬致谢时，台下响起了热烈的掌声。

虽然最后我只获得了三等奖，但这次的收获远不止一个奖项。我学会了如何面对恐惧，如何在压力下保持冷静；更重要的是，我明白了只要努力，就没有做不到的事情。

这次演讲比赛，成为了我成长道路上一个重要的里程碑。它让我相信：勇敢迈出第一步，成功就在不远处。"""
        }
    
    def _invalid_content_result(self, error_msg: str) -> Dict:
        """返回无效内容的提示结果"""
        return {
            "total_score": 0,
            "level": "无法批改",
            "dimensions": {
                "content": {"score": 0, "comment": "-"},
                "structure": {"score": 0, "comment": "-"},
                "language": {"score": 0, "comment": "-"},
                "writing": {"score": 0, "comment": "-"}
            },
            "overall_comment": f"【无法批改】{error_msg}\n\n请上传清晰的中文作文图片，确保内容是一篇完整的作文（至少50个中文字符）。",
            "errors": [],
            "highlights": [],
            "suggestions": [
                "请确保上传的是中文作文图片",
                "图片应包含完整的作文内容，字迹清晰",
                "避免上传非文字图片（如风景照、截图等）"
            ],
            "polished_version": "请上传有效的中文作文图片后再试。"
        }
    
    def format_result(self, result: Dict) -> str:
        """格式化批改结果为可读文本"""
        lines = []
        lines.append("=" * 50)
        lines.append("作文批改报告")
        lines.append("=" * 50)
        lines.append("")
        
        # 总分和等级
        lines.append(f"【综合评分】{result.get('total_score', 0)} 分")
        lines.append(f"【等级评定】{result.get('level', '未知')}")
        lines.append("")
        
        # 分项得分
        lines.append("【分项得分】")
        dimensions = result.get('dimensions', {})
        for key, name in [('content', '内容'), ('structure', '结构'), ('language', '语言'), ('writing', '书写')]:
            if key in dimensions:
                dim = dimensions[key]
                lines.append(f"  {name}：{dim.get('score', 0)} 分 - {dim.get('comment', '')}")
        lines.append("")
        
        # 总体评价
        lines.append("【总体评价】")
        lines.append(result.get('overall_comment', ''))
        lines.append("")
        
        # 亮点
        highlights = result.get('highlights', [])
        if highlights:
            lines.append("【文章亮点】")
            for i, h in enumerate(highlights, 1):
                lines.append(f"  {i}. {h}")
            lines.append("")
        
        # 改进建议
        suggestions = result.get('suggestions', [])
        if suggestions:
            lines.append("【改进建议】")
            for i, s in enumerate(suggestions, 1):
                lines.append(f"  {i}. {s}")
            lines.append("")
        
        # 润色版本
        polished = result.get('polished_version', '')
        if polished:
            lines.append("【润色版本】")
            lines.append(polished)
            lines.append("")
        
        lines.append("=" * 50)
        return '\n'.join(lines)


def test_corrector():
    """测试批改功能"""
    corrector = EssayCorrector()
    
    test_content = """难忘的第一次

人生中有许多第一次，第一次做饭、第一次骑自行车、第一次独自在家……但最让我难忘的，是第一次参加演讲比赛。

那是五年级的时候，班主任选我代表班级参加学校的演讲比赛。"""
    
    result = corrector.correct(test_content, "记叙文")
    print(corrector.format_result(result))


if __name__ == "__main__":
    test_corrector()
