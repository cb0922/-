"""
社会学科课题创作工具 - 配置文件
"""
import os
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

# Kimi API配置
KIMI_API_KEY = os.getenv("KIMI_API_KEY", "")
KIMI_API_BASE = os.getenv("KIMI_API_BASE", "https://api.moonshot.cn/v1")
KIMI_MODEL = os.getenv("KIMI_MODEL", "moonshot-v1-8k")

# 课题类型定义
RESEARCH_TYPES = {
    "教育实践": {
        "description": "基于教学实践的行动研究",
        "subtypes": ["课堂教学改革", "班级管理创新", "校本课程开发", "德育实践探索"]
    },
    "理论研究": {
        "description": "教育理论、教学理念的深入探讨",
        "subtypes": ["教育哲学", "学习理论", "课程理论", "评价理论"]
    },
    "调查研究": {
        "description": "通过问卷、访谈等方式收集数据的研究",
        "subtypes": ["现状调查", "问题诊断", "需求分析", "效果评估"]
    },
    "案例研究": {
        "description": "对典型案例的深入分析",
        "subtypes": ["教学案例", "学生个案", "学校案例", "区域案例"]
    },
    "实验研究": {
        "description": "通过实验验证假设的研究",
        "subtypes": ["教学实验", "课程实验", "评价实验", "干预研究"]
    }
}

# 学科领域
SUBJECT_AREAS = {
    "思想政治": ["道德与法治", "思想政治", "品德与社会", "法治教育"],
    "历史": ["中国历史", "世界历史", "历史教学", "史料教学"],
    "地理": ["自然地理", "人文地理", "区域地理", "地理实践"],
    "综合": ["跨学科主题", "项目式学习", "综合实践活动", "STEAM教育"]
}

# 课题阶段
RESEARCH_STAGES = [
    "选题阶段",
    "开题阶段", 
    "实施阶段",
    "中期检查",
    "结题阶段"
]

# 默认输出目录
OUTPUT_DIR = os.path.join(os.path.dirname(__file__), "output")
if not os.path.exists(OUTPUT_DIR):
    os.makedirs(OUTPUT_DIR)
