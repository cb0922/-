"""
课题文档管理模块
"""
import os
import json
import shutil
from datetime import datetime
from typing import Dict, List, Optional
from pathlib import Path


class ResearchDocumentManager:
    """课题文档管理器"""
    
    def __init__(self, base_dir: str = None):
        self.base_dir = base_dir or os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "projects")
        os.makedirs(self.base_dir, exist_ok=True)
    
    def create_project(self, title: str, subject: str, grade: str, 
                      research_type: str, keywords: List[str]) -> str:
        """
        创建新课题项目
        
        Returns:
            项目ID
        """
        project_id = f"{datetime.now().strftime('%Y%m%d%H%M%S')}"
        project_dir = os.path.join(self.base_dir, project_id)
        os.makedirs(project_dir, exist_ok=True)
        
        project_info = {
            "id": project_id,
            "title": title,
            "subject": subject,
            "grade": grade,
            "research_type": research_type,
            "keywords": keywords,
            "created_at": datetime.now().isoformat(),
            "updated_at": datetime.now().isoformat(),
            "status": "进行中",
            "stage": "选题阶段",
            "files": {}
        }
        
        self._save_project_info(project_id, project_info)
        return project_id
    
    def get_project(self, project_id: str) -> Optional[Dict]:
        """获取项目信息"""
        info_path = os.path.join(self.base_dir, project_id, "project.json")
        if os.path.exists(info_path):
            with open(info_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        return None
    
    def list_projects(self) -> List[Dict]:
        """列出所有项目"""
        projects = []
        if os.path.exists(self.base_dir):
            for project_id in os.listdir(self.base_dir):
                project_dir = os.path.join(self.base_dir, project_id)
                if os.path.isdir(project_dir):
                    project = self.get_project(project_id)
                    if project:
                        projects.append(project)
        return sorted(projects, key=lambda x: x.get('created_at', ''), reverse=True)
    
    def update_project(self, project_id: str, updates: Dict) -> bool:
        """更新项目信息"""
        project = self.get_project(project_id)
        if not project:
            return False
        
        project.update(updates)
        project['updated_at'] = datetime.now().isoformat()
        self._save_project_info(project_id, project)
        return True
    
    def save_content(self, project_id: str, section: str, content: str) -> str:
        """
        保存章节内容
        
        Returns:
            文件路径
        """
        project_dir = os.path.join(self.base_dir, project_id)
        os.makedirs(project_dir, exist_ok=True)
        
        filename = f"{section}.md"
        filepath = os.path.join(project_dir, filename)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)
        
        # 更新项目文件列表
        project = self.get_project(project_id)
        if project:
            project['files'][section] = {
                'path': filename,
                'updated_at': datetime.now().isoformat()
            }
            self._save_project_info(project_id, project)
        
        return filepath
    
    def get_content(self, project_id: str, section: str) -> Optional[str]:
        """获取章节内容"""
        filepath = os.path.join(self.base_dir, project_id, f"{section}.md")
        if os.path.exists(filepath):
            with open(filepath, 'r', encoding='utf-8') as f:
                return f.read()
        return None
    
    def export_project(self, project_id: str, format: str = "markdown") -> str:
        """
        导出项目
        
        Returns:
            导出文件路径
        """
        project = self.get_project(project_id)
        if not project:
            raise ValueError(f"项目不存在: {project_id}")
        
        project_dir = os.path.join(self.base_dir, project_id)
        export_dir = os.path.join(os.path.dirname(self.base_dir), "exports")
        os.makedirs(export_dir, exist_ok=True)
        
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        
        if format == "markdown":
            return self._export_markdown(project, project_dir, export_dir, timestamp)
        elif format == "docx":
            return self._export_docx(project, project_dir, export_dir, timestamp)
        else:
            raise ValueError(f"不支持的导出格式: {format}")
    
    def _export_markdown(self, project: Dict, project_dir: str, 
                         export_dir: str, timestamp: str) -> str:
        """导出为Markdown"""
        filename = f"{project['title']}_{timestamp}.md"
        filepath = os.path.join(export_dir, filename)
        
        lines = []
        lines.append(f"# {project['title']}")
        lines.append("")
        lines.append(f"- **学科**: {project['subject']}")
        lines.append(f"- **年级**: {project['grade']}")
        lines.append(f"- **类型**: {project['research_type']}")
        lines.append(f"- **关键词**: {', '.join(project['keywords'])}")
        lines.append(f"- **创建时间**: {project['created_at']}")
        lines.append("")
        lines.append("---")
        lines.append("")
        
        # 按顺序合并所有章节
        sections = ['选题报告', '开题报告', '研究方案', '文献综述', 
                   '研究报告', '结题报告', '研究成果']
        
        for section in sections:
            content = self.get_content(project['id'], section)
            if content:
                lines.append(content)
                lines.append("")
                lines.append("---")
                lines.append("")
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write('\n'.join(lines))
        
        return filepath
    
    def _export_docx(self, project: Dict, project_dir: str, 
                     export_dir: str, timestamp: str) -> str:
        """导出为Word文档（需要安装python-docx）"""
        try:
            from docx import Document
            from docx.shared import Pt, RGBColor
            from docx.enum.text import WD_ALIGN_PARAGRAPH
        except ImportError:
            raise ImportError("请安装python-docx: pip install python-docx")
        
        filename = f"{project['title']}_{timestamp}.docx"
        filepath = os.path.join(export_dir, filename)
        
        doc = Document()
        
        # 标题
        title = doc.add_heading(project['title'], 0)
        title.alignment = WD_ALIGN_PARAGRAPH.CENTER
        
        # 基本信息
        doc.add_paragraph(f"学科: {project['subject']}")
        doc.add_paragraph(f"年级: {project['grade']}")
        doc.add_paragraph(f"类型: {project['research_type']}")
        doc.add_paragraph(f"关键词: {', '.join(project['keywords'])}")
        
        doc.add_paragraph()
        
        # 合并所有章节
        sections = ['选题报告', '开题报告', '研究方案', '文献综述', 
                   '研究报告', '结题报告', '研究成果']
        
        for section in sections:
            content = self.get_content(project['id'], section)
            if content:
                doc.add_heading(section, level=1)
                doc.add_paragraph(content)
        
        doc.save(filepath)
        return filepath
    
    def delete_project(self, project_id: str) -> bool:
        """删除项目"""
        project_dir = os.path.join(self.base_dir, project_id)
        if os.path.exists(project_dir):
            shutil.rmtree(project_dir)
            return True
        return False
    
    def _save_project_info(self, project_id: str, info: Dict):
        """保存项目信息"""
        info_path = os.path.join(self.base_dir, project_id, "project.json")
        os.makedirs(os.path.dirname(info_path), exist_ok=True)
        with open(info_path, 'w', encoding='utf-8') as f:
            json.dump(info, f, ensure_ascii=False, indent=2)


if __name__ == "__main__":
    # 测试
    manager = ResearchDocumentManager()
    
    # 创建项目
    project_id = manager.create_project(
        "测试课题",
        "思想政治",
        "高中",
        "教育实践",
        ["核心素养", "议题式教学"]
    )
    print(f"创建项目: {project_id}")
    
    # 保存内容
    manager.save_content(project_id, "选题报告", "# 选题报告\n\n这是测试内容...")
    
    # 获取项目
    project = manager.get_project(project_id)
    print(f"项目标题: {project['title']}")
    
    # 列出所有项目
    projects = manager.list_projects()
    print(f"项目总数: {len(projects)}")
