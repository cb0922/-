"""
社会学科课题创作核心模块
"""
import json
import re
from typing import Dict, List, Optional, Tuple
from datetime import datetime

# 尝试导入openai
try:
    from openai import OpenAI
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False
    print("警告: openai模块未安装，将使用模拟模式")

import sys
sys.path.append(os.path.dirname(os.path.dirname(__file__)))
from config import KIMI_API_KEY, KIMI_API_BASE, KIMI_MODEL, RESEARCH_TYPES, SUBJECT_AREAS


class SubjectResearchGenerator:
    """社会学科课题创作生成器"""
    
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
    
    def generate_topics(self, subject: str, grade: str, research_type: str, 
                       keywords: List[str] = None, count: int = 5) -> List[Dict]:
        """
        生成课题选题建议
        
        Args:
            subject: 学科（思想政治/历史/地理/综合）
            grade: 年级（小学/初中/高中）
            research_type: 课题类型
            keywords: 关键词列表
            count: 生成选题数量
            
        Returns:
            选题建议列表
        """
        if not self.client:
            return self._mock_topics(subject, grade, research_type, count)
        
        keyword_str = "、".join(keywords) if keywords else "无特定要求"
        
        prompt = f"""你是一位资深的教育科研专家，擅长指导中小学教师进行课题研究和论文写作。

请为{grade}{subject}学科的老师生成{count}个高质量的课题选题建议。

要求：
1. 课题类型：{research_type}
2. 研究关键词：{keyword_str}
3. 选题要紧密结合{grade}{subject}教学实际
4. 选题要有创新性、可行性和实践价值
5. 题目表述要规范、准确、简洁

请按以下JSON格式返回：
{{
    "topics": [
        {{
            "title": "课题标题",
            "background": "研究背景（100字左右）",
            "significance": "研究意义（100字左右）",
            "innovation": "创新点（50字左右）",
            "feasibility": "可行性分析（50字左右）",
            "keywords": ["关键词1", "关键词2", "关键词3"]
        }}
    ]
}}

只返回JSON格式数据，不要其他说明文字。"""

        try:
            response = self.client.chat.completions.create(
                model=KIMI_MODEL,
                messages=[
                    {"role": "system", "content": "你是一位专业的教育科研指导专家，擅长为中小学教师提供课题选题建议。"},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.8,
                max_tokens=3000
            )
            
            result_text = response.choices[0].message.content
            result = self._parse_json(result_text)
            return result.get("topics", [])
            
        except Exception as e:
            print(f"生成选题失败: {e}")
            return self._mock_topics(subject, grade, research_type, count)
    
    def generate_outline(self, title: str, subject: str, grade: str, 
                        research_type: str, keywords: List[str]) -> Dict:
        """
        生成课题大纲
        
        Args:
            title: 课题标题
            subject: 学科
            grade: 年级
            research_type: 课题类型
            keywords: 关键词
            
        Returns:
            课题大纲
        """
        if not self.client:
            return self._mock_outline(title, subject, research_type)
        
        keyword_str = "、".join(keywords) if keywords else ""
        
        prompt = f"""请为以下课题生成详细的研究大纲：

课题名称：{title}
学科领域：{grade}{subject}
课题类型：{research_type}
关键词：{keyword_str}

请生成包含以下内容的完整大纲：
1. 研究背景与意义
2. 国内外研究现状
3. 研究目标与内容
4. 研究方法
5. 研究步骤与时间安排
6. 预期成果

请按以下JSON格式返回：
{{
    "outline": {{
        "title": "课题标题",
        "background": {{
            "policy": "政策背景",
            "practice": "实践背景",
            "theory": "理论背景"
        }},
        "significance": {{
            "theoretical": "理论意义",
            "practical": "实践意义"
        }},
        "literature_review": "文献综述要点",
        "objectives": ["目标1", "目标2", "目标3"],
        "content": [
            {{
                "section": "研究内容1",
                "subsections": ["子内容1", "子内容2"]
            }}
        ],
        "methods": ["方法1", "方法2", "方法3"],
        "timeline": [
            {{"stage": "第一阶段", "time": "2024.3-2024.6", "tasks": ["任务1", "任务2"]}},
            {{"stage": "第二阶段", "time": "2024.7-2024.12", "tasks": ["任务1", "任务2"]}},
            {{"stage": "第三阶段", "time": "2025.1-2025.6", "tasks": ["任务1", "任务2"]}}
        ],
        "expected_outcomes": ["成果1", "成果2", "成果3"]
    }}
}}

只返回JSON格式数据，不要其他说明文字。"""

        try:
            response = self.client.chat.completions.create(
                model=KIMI_MODEL,
                messages=[
                    {"role": "system", "content": "你是一位专业的教育科研指导专家，擅长为中小学教师设计课题研究方案。"},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.7,
                max_tokens=4000
            )
            
            result_text = response.choices[0].message.content
            result = self._parse_json(result_text)
            return result.get("outline", {})
            
        except Exception as e:
            print(f"生成大纲失败: {e}")
            return self._mock_outline(title, subject, research_type)
    
    def generate_content(self, section: str, outline: Dict, word_count: int = 1000,
                        style: str = "学术") -> str:
        """
        生成课题具体内容
        
        Args:
            section: 章节名称（如"研究背景"、"文献综述"等）
            outline: 课题大纲
            word_count: 字数要求
            style: 写作风格
            
        Returns:
            生成的内容
        """
        if not self.client:
            return self._mock_content(section, word_count)
        
        prompt = f"""请为课题《{outline.get('title', '')}》的"{section}"部分撰写内容。

课题信息：
- 学科：{outline.get('subject', '')}
- 类型：{outline.get('research_type', '')}
- 关键词：{', '.join(outline.get('keywords', []))}

大纲要点：
{json.dumps(outline.get(section, {}), ensure_ascii=False, indent=2)}

写作要求：
1. 字数：约{word_count}字
2. 风格：{style}风格
3. 内容要紧扣主题，逻辑清晰
4. 语言要规范、专业
5. 适当引用教育理论和实践案例
6. 体现社会学科的特点（关注社会、人文关怀、思辨能力等）

请直接返回正文内容，不需要标题。"""

        try:
            response = self.client.chat.completions.create(
                model=KIMI_MODEL,
                messages=[
                    {"role": "system", "content": "你是一位专业的教育科研写作专家，擅长撰写高质量的课题研究文本。"},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.7,
                max_tokens=4000
            )
            
            return response.choices[0].message.content
            
        except Exception as e:
            print(f"生成内容失败: {e}")
            return self._mock_content(section, word_count)
    
    def polish_text(self, text: str, section_type: str = "general") -> Dict:
        """
        润色课题文本
        
        Args:
            text: 原始文本
            section_type: 章节类型
            
        Returns:
            润色结果
        """
        if not self.client:
            return self._mock_polish(text)
        
        prompt = f"""请对以下课题文本进行专业润色：

文本类型：{section_type}

原文：
{text}

请从以下方面进行润色：
1. 语言表达：使语言更加规范、流畅、专业
2. 逻辑结构：优化段落结构和逻辑关系
3. 学术规范：符合教育科研论文写作规范
4. 内容充实：补充必要的理论和案例支撑

请按以下JSON格式返回：
{{
    "polished_text": "润色后的完整文本",
    "changes": [
        {{
            "original": "原文片段",
            "modified": "修改后",
            "reason": "修改原因"
        }}
    ],
    "suggestions": ["改进建议1", "改进建议2"]
}}

只返回JSON格式数据。"""

        try:
            response = self.client.chat.completions.create(
                model=KIMI_MODEL,
                messages=[
                    {"role": "system", "content": "你是一位专业的教育科研论文编辑，擅长润色和提升课题文本质量。"},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.6,
                max_tokens=4000
            )
            
            result_text = response.choices[0].message.content
            return self._parse_json(result_text)
            
        except Exception as e:
            print(f"润色失败: {e}")
            return self._mock_polish(text)
    
    def _parse_json(self, text: str) -> Dict:
        """解析JSON结果"""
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
        
        return {"raw": text}
    
    def _mock_topics(self, subject: str, grade: str, research_type: str, count: int) -> List[Dict]:
        """模拟选题结果"""
        topics = [
            {
                "title": f"{grade}{subject}项目式学习的实践研究",
                "background": "随着新课程改革的深入推进，项目式学习作为一种新型教学方式受到广泛关注。",
                "significance": "探索项目式学习在{subject}教学中的有效实施策略，促进学生核心素养发展。",
                "innovation": "构建适合{grade}学生的项目式学习模式。",
                "feasibility": "研究者具有丰富的教学经验和研究基础。",
                "keywords": ["项目式学习", subject, "核心素养"]
            },
            {
                "title": f"基于核心素养的{grade}{subject}大单元教学设计研究",
                "background": "核心素养导向的课程改革要求改变传统的课时教学设计模式。",
                "significance": "为大单元教学在{subject}学科的实施提供可操作的范式。",
                "innovation": "构建{subject}学科大单元教学设计框架。",
                "feasibility": "学校支持教学改革，研究团队力量雄厚。",
                "keywords": ["核心素养", "大单元教学", subject]
            },
            {
                "title": f"{grade}{subject}情境教学的策略与效果研究",
                "background": "情境教学是{subject}学科重要的教学方法，但实践中存在情境创设不当等问题。",
                "significance": "优化情境教学策略，提升{subject}课堂教学效果。",
                "innovation": "建立{subject}情境教学的评价指标体系。",
                "feasibility": "研究者长期从事{subject}教学，积累了丰富案例。",
                "keywords": ["情境教学", "教学策略", subject]
            },
            {
                "title": f"信息技术与{grade}{subject}教学深度融合的实践研究",
                "background": "教育信息化2.0时代，信息技术与学科教学的融合成为必然趋势。",
                "significance": "探索信息技术在{subject}教学中的创新应用模式。",
                "innovation": "构建信息技术支持的{subject}智慧课堂模式。",
                "feasibility": "学校具备良好的信息化基础设施。",
                "keywords": ["信息技术", "深度融合", subject]
            },
            {
                "title": f"{grade}{subject}议题式教学的实践探索",
                "background": "议题式教学是落实活动型学科课程的重要抓手。",
                "significance": "为{subject}议题式教学提供实践经验和理论支撑。",
                "innovation": "开发系列议题式教学案例资源。",
                "feasibility": "研究者具有相关研究基础和教学实践经验。",
                "keywords": ["议题式教学", "活动型课程", subject]
            }
        ]
        return topics[:count]
    
    def _mock_outline(self, title: str, subject: str, research_type: str) -> Dict:
        """模拟大纲结果"""
        return {
            "title": title,
            "background": {
                "policy": "新课程改革强调学科核心素养的培养",
                "practice": "当前教学中存在重知识轻能力、重讲授轻探究等问题",
                "theory": "建构主义学习理论、情境认知理论为本研究提供理论支撑"
            },
            "significance": {
                "theoretical": "丰富{subject}学科教学理论，拓展教学研究视野",
                "practical": "为一线教师提供可操作的教学改进方案"
            },
            "literature_review": "国内外学者对相关问题进行了广泛研究...",
            "objectives": [
                "探索适合{subject}学科的有效教学策略",
                "构建科学的教学评价体系",
                "形成可推广的教学案例资源"
            ],
            "content": [
                {"section": "现状调查与分析", "subsections": ["问卷调查", "课堂观察", "访谈分析"]},
                {"section": "教学策略研究", "subsections": ["策略设计", "策略实施", "效果检验"]},
                {"section": "案例开发与推广", "subsections": ["典型案例开发", "教学资源建设", "推广应用"]}
            ],
            "methods": ["文献研究法", "问卷调查法", "行动研究法", "案例研究法"],
            "timeline": [
                {"stage": "准备阶段", "time": "2024.3-2024.6", "tasks": ["文献查阅", "方案设计", "工具开发"]},
                {"stage": "实施阶段", "time": "2024.7-2024.12", "tasks": ["现状调查", "策略实施", "数据收集"]},
                {"stage": "总结阶段", "time": "2025.1-2025.6", "tasks": ["数据分析", "论文撰写", "成果推广"]}
            ],
            "expected_outcomes": [
                "研究报告1份",
                "教学案例集1本",
                "发表论文2-3篇",
                "教学资源包1套"
            ]
        }
    
    def _mock_content(self, section: str, word_count: int) -> str:
        """模拟内容生成"""
        return f"【{section}】（模拟内容，约{word_count}字）\n\n这里是{section}的模拟内容。在实际使用时，将调用AI生成高质量、专业的课题文本内容。内容将紧扣社会学科特点，体现教育科研的规范性和学术性。"
    
    def _mock_polish(self, text: str) -> Dict:
        """模拟润色结果"""
        return {
            "polished_text": text + "\n\n【已润色】",
            "changes": [
                {"original": "原文", "modified": "修改后", "reason": "使表达更加规范"}
            ],
            "suggestions": ["建议增加理论支撑", "建议补充具体案例"]
        }


import os

if __name__ == "__main__":
    # 测试
    generator = SubjectResearchGenerator()
    
    # 测试选题生成
    print("=" * 50)
    print("测试选题生成")
    print("=" * 50)
    topics = generator.generate_topics("思想政治", "高中", "教育实践", ["核心素养", "议题式教学"], 3)
    for i, topic in enumerate(topics, 1):
        print(f"\n选题{i}: {topic['title']}")
        print(f"  背景: {topic['background'][:50]}...")
    
    # 测试大纲生成
    print("\n" + "=" * 50)
    print("测试大纲生成")
    print("=" * 50)
    outline = generator.generate_outline(
        "高中思想政治议题式教学的实践研究",
        "思想政治",
        "高中",
        "教育实践",
        ["议题式教学", "核心素养"]
    )
    print(f"课题: {outline.get('title', '')}")
    print(f"研究方法: {', '.join(outline.get('methods', []))}")
