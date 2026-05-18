"""
GUI界面 - 使用Tkinter
"""
import os
import sys
import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
from pathlib import Path

from ocr_module import EssayOCR
from corrector import EssayCorrector


class EssayCorrectorGUI:
    """作文批改工具GUI"""
    
    def __init__(self, root):
        self.root = root
        self.root.title("AI作文批改工具")
        self.root.geometry("1200x800")
        self.root.minsize(1000, 700)
        
        # 初始化模块
        self.ocr = None
        self.corrector = None
        self.current_text = ""
        
        # 创建界面
        self._create_menu()
        self._create_main_layout()
        self._create_api_key_dialog()
    
    def _create_menu(self):
        """创建菜单栏"""
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)
        
        # 文件菜单
        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="文件", menu=file_menu)
        file_menu.add_command(label="打开图片", command=self._open_image)
        file_menu.add_command(label="打开PDF", command=self._open_pdf)
        file_menu.add_separator()
        file_menu.add_command(label="保存结果", command=self._save_result)
        file_menu.add_separator()
        file_menu.add_command(label="退出", command=self.root.quit)
        
        # 设置菜单
        settings_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="设置", menu=settings_menu)
        settings_menu.add_command(label="设置API Key", command=self._show_api_dialog)
    
    def _create_main_layout(self):
        """创建主界面布局"""
        # 主框架
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # 配置网格权重
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(2, weight=1)
        
        # 标题
        title_label = ttk.Label(
            main_frame, 
            text="AI作文批改工具", 
            font=("Microsoft YaHei", 20, "bold")
        )
        title_label.grid(row=0, column=0, columnspan=2, pady=(0, 10))
        
        # 按钮区域
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=1, column=0, columnspan=2, pady=(0, 10))
        
        ttk.Button(
            button_frame, 
            text="📷 打开图片", 
            command=self._open_image
        ).pack(side=tk.LEFT, padx=5)
        
        ttk.Button(
            button_frame, 
            text="📄 打开PDF", 
            command=self._open_pdf
        ).pack(side=tk.LEFT, padx=5)
        
        ttk.Button(
            button_frame, 
            text="✂️ 开始批改", 
            command=self._start_correction
        ).pack(side=tk.LEFT, padx=5)
        
        ttk.Button(
            button_frame, 
            text="💾 保存结果", 
            command=self._save_result
        ).pack(side=tk.LEFT, padx=5)
        
        # 作文类型选择
        type_frame = ttk.Frame(button_frame)
        type_frame.pack(side=tk.LEFT, padx=20)
        ttk.Label(type_frame, text="作文类型:").pack(side=tk.LEFT)
        self.essay_type = ttk.Combobox(
            type_frame, 
            values=["记叙文", "议论文", "说明文", "应用文", "散文"],
            width=10,
            state="readonly"
        )
        self.essay_type.set("记叙文")
        self.essay_type.pack(side=tk.LEFT, padx=5)
        
        # 左侧：原文输入
        left_frame = ttk.LabelFrame(main_frame, text="作文原文", padding="5")
        left_frame.grid(row=2, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), padx=(0, 5))
        left_frame.columnconfigure(0, weight=1)
        left_frame.rowconfigure(0, weight=1)
        
        self.input_text = scrolledtext.ScrolledText(
            left_frame, 
            wrap=tk.WORD, 
            font=("Microsoft YaHei", 12),
            padx=10,
            pady=10
        )
        self.input_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # 字数统计
        self.word_count_label = ttk.Label(left_frame, text="字数: 0")
        self.word_count_label.grid(row=1, column=0, sticky=tk.W, pady=(5, 0))
        self.input_text.bind('<KeyRelease>', self._update_word_count)
        
        # 右侧：批改结果
        right_frame = ttk.LabelFrame(main_frame, text="批改结果", padding="5")
        right_frame.grid(row=2, column=1, sticky=(tk.W, tk.E, tk.N, tk.S), padx=(5, 0))
        right_frame.columnconfigure(0, weight=1)
        right_frame.rowconfigure(0, weight=1)
        
        self.result_text = scrolledtext.ScrolledText(
            right_frame, 
            wrap=tk.WORD, 
            font=("Microsoft YaHei", 11),
            padx=10,
            pady=10,
            fg="#333333"
        )
        self.result_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # 状态栏
        self.status_label = ttk.Label(
            main_frame, 
            text="就绪 - 请先设置Kimi API Key",
            relief=tk.SUNKEN,
            anchor=tk.W
        )
        self.status_label.grid(row=3, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(10, 0))
    
    def _create_api_key_dialog(self):
        """创建API Key设置对话框"""
        self.api_dialog = None
        self.api_key_var = tk.StringVar()
        
        # 检查环境变量
        from config import KIMI_API_KEY
        if KIMI_API_KEY:
            self.api_key_var.set(KIMI_API_KEY)
            self._init_modules(KIMI_API_KEY)
        else:
            self.root.after(500, self._show_api_dialog)
    
    def _show_api_dialog(self):
        """显示API Key设置对话框"""
        if self.api_dialog and self.api_dialog.winfo_exists():
            self.api_dialog.lift()
            return
        
        self.api_dialog = tk.Toplevel(self.root)
        self.api_dialog.title("设置Kimi API Key")
        self.api_dialog.geometry("500x200")
        self.api_dialog.transient(self.root)
        self.api_dialog.grab_set()
        
        frame = ttk.Frame(self.api_dialog, padding="20")
        frame.pack(fill=tk.BOTH, expand=True)
        
        ttk.Label(
            frame, 
            text="请输入你的Kimi API Key:",
            font=("Microsoft YaHei", 11)
        ).pack(anchor=tk.W, pady=(0, 10))
        
        entry = ttk.Entry(
            frame, 
            textvariable=self.api_key_var,
            show="*",
            width=50
        )
        entry.pack(fill=tk.X, pady=(0, 10))
        
        btn_frame = ttk.Frame(frame)
        btn_frame.pack(fill=tk.X, pady=(10, 0))
        
        ttk.Button(
            btn_frame,
            text="保存",
            command=self._save_api_key
        ).pack(side=tk.RIGHT, padx=5)
        
        ttk.Button(
            btn_frame,
            text="取消",
            command=self.api_dialog.destroy
        ).pack(side=tk.RIGHT, padx=5)
        
        # 提示信息
        ttk.Label(
            frame,
            text="提示：API Key可在 https://platform.moonshot.cn/ 获取",
            foreground="gray",
            font=("Microsoft YaHei", 9)
        ).pack(anchor=tk.W, pady=(10, 0))
    
    def _save_api_key(self):
        """保存API Key"""
        api_key = self.api_key_var.get().strip()
        if not api_key:
            messagebox.showwarning("警告", "请输入API Key")
            return
        
        # 保存到环境变量文件
        env_path = Path(".env")
        with open(env_path, "w", encoding="utf-8") as f:
            f.write(f"KIMI_API_KEY={api_key}\n")
        
        self._init_modules(api_key)
        self.api_dialog.destroy()
        messagebox.showinfo("成功", "API Key已保存")
    
    def _init_modules(self, api_key: str):
        """初始化OCR和批改模块"""
        self.status_label.config(text="正在初始化OCR模型...")
        self.root.update()
        
        # 初始化OCR
        try:
            self.ocr = EssayOCR(use_gpu=False)
            self.status_label.config(text="OCR模型加载完成")
        except Exception as e:
            self.status_label.config(text=f"OCR加载失败: {e}")
        
        # 初始化批改器
        self.corrector = EssayCorrector(api_key)
        self.status_label.config(text="就绪 - 可以开始批改作文了")
    
    def _open_image(self):
        """打开图片文件"""
        file_path = filedialog.askopenfilename(
            title="选择作文图片",
            filetypes=[
                ("图片文件", "*.png *.jpg *.jpeg *.bmp *.tiff"),
                ("所有文件", "*.*")
            ]
        )
        
        if not file_path:
            return
        
        if not self.ocr:
            messagebox.showwarning("警告", "OCR模块未初始化，请检查依赖安装")
            return
        
        self.status_label.config(text="正在识别图片...")
        self.root.update()
        
        text, details = self.ocr.recognize_image(file_path)
        
        if text:
            self.input_text.delete(1.0, tk.END)
            self.input_text.insert(1.0, text)
            self._update_word_count()
            self.status_label.config(text=f"识别完成 - 共识别 {len(details)} 个文本区域")
        else:
            messagebox.showerror("错误", "未能识别到文字，请检查图片质量")
            self.status_label.config(text="识别失败")
    
    def _open_pdf(self):
        """打开PDF文件"""
        file_path = filedialog.askopenfilename(
            title="选择PDF文件",
            filetypes=[("PDF文件", "*.pdf")]
        )
        
        if not file_path:
            return
        
        if not self.ocr:
            messagebox.showwarning("警告", "OCR模块未初始化")
            return
        
        self.status_label.config(text="正在识别PDF...")
        self.root.update()
        
        text, details = self.ocr.recognize_pdf(file_path)
        
        if text:
            self.input_text.delete(1.0, tk.END)
            self.input_text.insert(1.0, text)
            self._update_word_count()
            self.status_label.config(text=f"识别完成 - 共识别 {len(details)} 个文本区域")
        else:
            messagebox.showerror("错误", "PDF识别失败，请确保已安装poppler")
            self.status_label.config(text="识别失败")
    
    def _start_correction(self):
        """开始批改"""
        content = self.input_text.get(1.0, tk.END).strip()
        
        if not content:
            messagebox.showwarning("警告", "请先输入或导入作文内容")
            return
        
        if not self.corrector:
            messagebox.showwarning("警告", "请先设置Kimi API Key")
            self._show_api_dialog()
            return
        
        essay_type = self.essay_type.get()
        
        self.status_label.config(text="正在批改中，请稍候...")
        self.root.update()
        
        # 在新线程中执行（避免界面卡顿）
        import threading
        def do_correction():
            result = self.corrector.correct(content, essay_type)
            formatted = self.corrector.format_result(result)
            
            # 在主线程更新界面
            self.root.after(0, lambda: self._show_result(formatted, result))
        
        threading.Thread(target=do_correction, daemon=True).start()
    
    def _show_result(self, formatted_text: str, result: dict):
        """显示批改结果"""
        self.result_text.delete(1.0, tk.END)
        self.result_text.insert(1.0, formatted_text)
        self.current_result = result
        self.status_label.config(text=f"批改完成 - 得分: {result.get('total_score', 0)} 分")
    
    def _save_result(self):
        """保存批改结果"""
        if not hasattr(self, 'current_result'):
            messagebox.showwarning("警告", "没有可保存的批改结果")
            return
        
        file_path = filedialog.asksaveasfilename(
            title="保存批改结果",
            defaultextension=".txt",
            filetypes=[("文本文件", "*.txt"), ("所有文件", "*.*")]
        )
        
        if not file_path:
            return
        
        try:
            with open(file_path, "w", encoding="utf-8") as f:
                f.write(self.result_text.get(1.0, tk.END))
            messagebox.showinfo("成功", f"结果已保存到:\n{file_path}")
        except Exception as e:
            messagebox.showerror("错误", f"保存失败: {e}")
    
    def _update_word_count(self, event=None):
        """更新字数统计"""
        text = self.input_text.get(1.0, tk.END)
        # 计算中文字符数（不含空格和换行）
        import re
        chinese_chars = len(re.findall(r'[\u4e00-\u9fff]', text))
        total_chars = len(text.replace('\n', '').replace(' ', ''))
        self.word_count_label.config(text=f"中文字符: {chinese_chars} | 总字符: {total_chars}")


def main():
    """主函数"""
    root = tk.Tk()
    
    # 设置DPI感知（Windows）
    try:
        from ctypes import windll
        windll.shcore.SetProcessDpiAwareness(1)
    except:
        pass
    
    # 设置主题
    style = ttk.Style()
    style.theme_use('clam')
    
    app = EssayCorrectorGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
