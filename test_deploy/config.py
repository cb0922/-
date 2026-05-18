"""
配置文件
"""
import os
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

# Kimi API配置
KIMI_API_KEY = os.getenv("KIMI_API_KEY", "")
KIMI_API_BASE = "https://api.moonshot.cn/v1"
KIMI_MODEL = "moonshot-v1-8k"  # 或 moonshot-v1-32k 用于长作文

# OCR配置
OCR_LANGUAGE = "ch"  # 中文识别
OCR_USE_GPU = False  # 是否使用GPU（需要CUDA环境）

# 输出配置
OUTPUT_DIR = "output"

# 作文批改Prompt模板
CORRECTION_PROMPT = """你是一位资深的中文作文批改老师，请对以下作文进行详细批改。

【作文类型】{essay_type}
【作文内容】
{content}

请按以下JSON格式返回结果：
{{
    "total_score": <总分0-100>,
    "level": "<优秀|良好|合格|待提高>",
    "dimensions": {{
        "content": {{"score": <内容分0-30>, "comment": "<评价>"}},
        "structure": {{"score": <结构分0-25>, "comment": "<评价>"}},
        "language": {{"score": <语言分0-25>, "comment": "<评价>"}},
        "writing": {{"score": <书写分0-20>, "comment": "<评价>"}}
    }},
    "overall_comment": "<总体评价，200字>",
    "errors": [
        {{"type": "spelling|grammar", "original": "<错误原文>", "suggestion": "<修改建议>", "explanation": "<说明>"}}
    ],
    "highlights": ["<亮点1>", "<亮点2>"],
    "suggestions": ["<建议1>", "<建议2>"],
    "polished_version": "<润色后的完整作文>"
}}

评分标准：
- 内容（30分）：主题明确、立意深刻、选材恰当
- 结构（25分）：层次清晰、详略得当、过渡自然  
- 语言（25分）：语言流畅、表达准确、善用修辞
- 书写（20分）：标点正确、格式规范

润色要求：
1. 保持原文主题和核心观点
2. 优化语言表达，提升文采
3. 修正语法和标点错误
4. 增强文章逻辑性和感染力"""
