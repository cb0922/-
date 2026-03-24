#!/usr/bin/env python3
"""
Web Crawler Desktop Application
比赛通知爬虫桌面应用程序 - GUI界面
"""
import sys
import os
import subprocess
import json
from datetime import datetime
from pathlib import Path
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QLabel, QLineEdit, QTextEdit, QTableWidget, QTableWidgetItem,
    QTabWidget, QFileDialog, QMessageBox, QProgressBar, QSpinBox,
    QComboBox, QCheckBox, QGroupBox, QSplitter, QSystemTrayIcon, QMenu,
    QStatusBar, QToolBar, QFrame
)
from PyQt6.QtCore import Qt, QThread, pyqtSignal, QTimer, QSettings
from PyQt6.QtGui import QAction, QIcon, QFont, QPixmap, QKeySequence
import asyncio


class CrawlerWorker(QThread):
    """爬虫工作线程"""
    progress_signal = pyqtSignal(str)
    finished_signal = pyqtSignal(bool, str)
    
    def __init__(self, urls_file, mode="all", use_dynamic=False, output_dir="./output"):
        super().__init__()
        self.urls_file = urls_file
        self.mode = mode
        self.use_dynamic = use_dynamic
        self.output_dir = output_dir
        
    def run(self):
        """运行爬虫"""
        try:
            self.progress_signal.emit("Starting crawler...")
            
            # 构建命令
            cmd = [
                sys.executable, "enhanced_crawler.py",
                "--urls", self.urls_file,
                "--mode", self.mode,
                "--output", self.output_dir
            ]
            
            if self.use_dynamic:
                cmd.append("--dynamic")
            
            self.progress_signal.emit(f"Command: {' '.join(cmd)}")
            
            # 执行爬虫
            process = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                encoding='utf-8',
                errors='ignore'
            )
            
            # 实时输出
            for line in process.stdout:
                self.progress_signal.emit(line.strip())
            
            process.wait()
            
            if process.returncode == 0:
                self.finished_signal.emit(True, "Crawl completed successfully!")
            else:
                self.finished_signal.emit(False, f"Crawl failed with code {process.returncode}")
                
        except Exception as e:
            self.finished_signal.emit(False, f"Error: {str(e)}")


class MainWindow(QMainWindow):
    """主窗口"""
    
    def __init__(self):
        super().__init__()
        self.setWindowTitle("比赛通知爬虫 - Competition Notice Crawler")
        self.setMinimumSize(1200, 800)
        
        # 设置应用图标
        self.set_app_icon()
        
        # 初始化设置
        self.settings = QSettings("CrawlerApp", "Settings")
        
        # 创建UI
        self.init_ui()
        
        # 加载保存的网址
        self.load_urls()
        
        # 检查定时任务
        self.setup_scheduler()
        
    def set_app_icon(self):
        """设置应用图标"""
        # 创建默认图标
        self.setWindowIcon(self.style().standardIcon(self.style().StandardPixmap.SP_ComputerIcon))
        
    def init_ui(self):
        """初始化UI"""
        # 创建中央部件
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # 主布局
        layout = QVBoxLayout(central_widget)
        layout.setSpacing(10)
        layout.setContentsMargins(10, 10, 10, 10)
        
        # 创建工具栏
        self.create_toolbar()
        
        # 创建标签页
        self.tabs = QTabWidget()
        layout.addWidget(self.tabs)
        
        # 添加各个标签页
        self.tabs.addTab(self.create_control_tab(), "控制台")
        self.tabs.addTab(self.create_urls_tab(), "网址管理")
        self.tabs.addTab(self.create_schedule_tab(), "定时任务")
        self.tabs.addTab(self.create_results_tab(), "结果查看")
        self.tabs.addTab(self.create_settings_tab(), "设置")
        
        # 状态栏
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        self.status_bar.showMessage("Ready")
        
    def create_toolbar(self):
        """创建工具栏"""
        toolbar = QToolBar()
        self.addToolBar(toolbar)
        
        # 开始爬取按钮
        start_action = QAction("开始爬取", self)
        start_action.setShortcut(QKeySequence("Ctrl+R"))
        start_action.triggered.connect(self.start_crawl)
        toolbar.addAction(start_action)
        
        toolbar.addSeparator()
        
        # 查看报告按钮
        report_action = QAction("查看报告", self)
        report_action.triggered.connect(self.open_latest_report)
        toolbar.addAction(report_action)
        
        # 查看PDF按钮
        pdf_action = QAction("查看PDF", self)
        pdf_action.triggered.connect(self.open_pdf_folder)
        toolbar.addAction(pdf_action)
        
    def create_control_tab(self):
        """创建控制台标签页"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        
        # 控制面板
        control_group = QGroupBox("爬取控制")
        control_layout = QVBoxLayout(control_group)
        
        # 模式选择
        mode_layout = QHBoxLayout()
        mode_layout.addWidget(QLabel("爬取模式:"))
        self.mode_combo = QComboBox()
        self.mode_combo.addItems(["all - 全部", "pdf - 仅PDF", "html - 仅HTML"])
        mode_layout.addWidget(self.mode_combo)
        mode_layout.addStretch()
        control_layout.addLayout(mode_layout)
        
        # 动态渲染选项
        self.dynamic_checkbox = QCheckBox("启用动态渲染 (Playwright) - 用于SPA网站")
        control_layout.addWidget(self.dynamic_checkbox)
        
        # 按钮区域
        button_layout = QHBoxLayout()
        
        self.start_btn = QPushButton("开始爬取")
        self.start_btn.setStyleSheet("""
            QPushButton {
                background-color: #2563eb;
                color: white;
                padding: 10px 20px;
                font-size: 14px;
                border-radius: 6px;
            }
            QPushButton:hover {
                background-color: #1d4ed8;
            }
            QPushButton:disabled {
                background-color: #9ca3af;
            }
        """)
        self.start_btn.clicked.connect(self.start_crawl)
        button_layout.addWidget(self.start_btn)
        
        self.stop_btn = QPushButton("停止")
        self.stop_btn.setEnabled(False)
        self.stop_btn.clicked.connect(self.stop_crawl)
        button_layout.addWidget(self.stop_btn)
        
        button_layout.addStretch()
        control_layout.addLayout(button_layout)
        
        # 进度条
        self.progress_bar = QProgressBar()
        self.progress_bar.setTextVisible(True)
        control_layout.addWidget(self.progress_bar)
        
        layout.addWidget(control_group)
        
        # 日志输出
        log_group = QGroupBox("运行日志")
        log_layout = QVBoxLayout(log_group)
        
        self.log_text = QTextEdit()
        self.log_text.setReadOnly(True)
        self.log_text.setFont(QFont("Consolas", 10))
        log_layout.addWidget(self.log_text)
        
        # 日志按钮
        log_btn_layout = QHBoxLayout()
        clear_btn = QPushButton("清空日志")
        clear_btn.clicked.connect(self.log_text.clear)
        log_btn_layout.addWidget(clear_btn)
        
        save_log_btn = QPushButton("保存日志")
        save_log_btn.clicked.connect(self.save_log)
        log_btn_layout.addWidget(save_log_btn)
        
        log_btn_layout.addStretch()
        log_layout.addLayout(log_btn_layout)
        
        layout.addWidget(log_group)
        
        return widget
        
    def create_urls_tab(self):
        """创建网址管理标签页"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        
        # 说明
        info_label = QLabel("管理要爬取的网址列表。每行一个网址，支持CSV格式。")
        layout.addWidget(info_label)
        
        # 网址表格
        self.urls_table = QTableWidget()
        self.urls_table.setColumnCount(4)
        self.urls_table.setHorizontalHeaderLabels(["网址", "名称", "分类", "操作"])
        self.urls_table.horizontalHeader().setStretchLastSection(True)
        layout.addWidget(self.urls_table)
        
        # 按钮区域
        btn_layout = QHBoxLayout()
        
        add_btn = QPushButton("添加网址")
        add_btn.clicked.connect(self.add_url)
        btn_layout.addWidget(add_btn)
        
        import_btn = QPushButton("导入CSV")
        import_btn.clicked.connect(self.import_csv)
        btn_layout.addWidget(import_btn)
        
        export_btn = QPushButton("导出CSV")
        export_btn.clicked.connect(self.export_csv)
        btn_layout.addWidget(export_btn)
        
        delete_btn = QPushButton("删除选中")
        delete_btn.clicked.connect(self.delete_selected_urls)
        btn_layout.addWidget(delete_btn)
        
        btn_layout.addStretch()
        layout.addLayout(btn_layout)
        
        return widget
        
    def create_schedule_tab(self):
        """创建定时任务标签页"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        
        # 启用定时任务
        self.schedule_checkbox = QCheckBox("启用定时自动爬取")
        layout.addWidget(self.schedule_checkbox)
        
        # 定时设置
        schedule_group = QGroupBox("定时设置")
        schedule_layout = QVBoxLayout(schedule_group)
        
        # 周期选择
        period_layout = QHBoxLayout()
        period_layout.addWidget(QLabel("运行周期:"))
        self.period_combo = QComboBox()
        self.period_combo.addItems(["每天", "每周", "每月", "自定义小时"])
        period_layout.addWidget(self.period_combo)
        
        period_layout.addWidget(QLabel("时间/间隔:"))
        self.interval_spin = QSpinBox()
        self.interval_spin.setRange(1, 168)
        self.interval_spin.setValue(24)
        period_layout.addWidget(self.interval_spin)
        period_layout.addWidget(QLabel("小时"))
        period_layout.addStretch()
        
        schedule_layout.addLayout(period_layout)
        
        # 下次运行时间
        next_run_layout = QHBoxLayout()
        next_run_layout.addWidget(QLabel("下次运行:"))
        self.next_run_label = QLabel("未设置")
        next_run_layout.addWidget(self.next_run_label)
        next_run_layout.addStretch()
        schedule_layout.addLayout(next_run_layout)
        
        # 保存按钮
        save_schedule_btn = QPushButton("保存定时设置")
        save_schedule_btn.clicked.connect(self.save_schedule)
        schedule_layout.addWidget(save_schedule_btn)
        
        layout.addWidget(schedule_group)
        
        # 运行历史
        history_group = QGroupBox("运行历史")
        history_layout = QVBoxLayout(history_group)
        
        self.history_table = QTableWidget()
        self.history_table.setColumnCount(4)
        self.history_table.setHorizontalHeaderLabels(["时间", "状态", "PDF数", "操作"])
        history_layout.addWidget(self.history_table)
        
        layout.addWidget(history_group)
        
        return widget
        
    def create_results_tab(self):
        """创建结果查看标签页"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        
        # 快捷操作
        quick_group = QGroupBox("快捷操作")
        quick_layout = QHBoxLayout(quick_group)
        
        view_report_btn = QPushButton("查看最新HTML报告")
        view_report_btn.setStyleSheet("padding: 15px; font-size: 14px;")
        view_report_btn.clicked.connect(self.open_latest_report)
        quick_layout.addWidget(view_report_btn)
        
        view_pdf_btn = QPushButton("打开PDF文件夹")
        view_pdf_btn.setStyleSheet("padding: 15px; font-size: 14px;")
        view_pdf_btn.clicked.connect(self.open_pdf_folder)
        quick_layout.addWidget(view_pdf_btn)
        
        refresh_btn = QPushButton("刷新结果")
        refresh_btn.setStyleSheet("padding: 15px; font-size: 14px;")
        refresh_btn.clicked.connect(self.refresh_results)
        quick_layout.addWidget(refresh_btn)
        
        layout.addWidget(quick_group)
        
        # 结果列表
        results_group = QGroupBox("爬取结果")
        results_layout = QVBoxLayout(results_group)
        
        self.results_table = QTableWidget()
        self.results_table.setColumnCount(5)
        self.results_table.setHorizontalHeaderLabels(["时间", "网址数", "PDF数", "报告", "操作"])
        results_layout.addWidget(self.results_table)
        
        layout.addWidget(results_group)
        
        return widget
        
    def create_settings_tab(self):
        """创建设置标签页"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        
        # 输出设置
        output_group = QGroupBox("输出设置")
        output_layout = QVBoxLayout(output_group)
        
        # 输出目录
        dir_layout = QHBoxLayout()
        dir_layout.addWidget(QLabel("输出目录:"))
        self.output_dir_edit = QLineEdit("./output")
        dir_layout.addWidget(self.output_dir_edit)
        browse_btn = QPushButton("浏览...")
        browse_btn.clicked.connect(self.browse_output_dir)
        dir_layout.addWidget(browse_btn)
        output_layout.addLayout(dir_layout)
        
        # 超时设置
        timeout_layout = QHBoxLayout()
        timeout_layout.addWidget(QLabel("请求超时(秒):"))
        self.timeout_spin = QSpinBox()
        self.timeout_spin.setRange(10, 300)
        self.timeout_spin.setValue(30)
        timeout_layout.addWidget(self.timeout_spin)
        timeout_layout.addStretch()
        output_layout.addLayout(timeout_layout)
        
        layout.addWidget(output_group)
        
        # 关于信息
        about_group = QGroupBox("关于")
        about_layout = QVBoxLayout(about_group)
        
        about_text = QLabel("""
            <h3>比赛通知爬虫桌面版</h3>
            <p>版本: 2.0</p>
            <p>功能: 自动抓取比赛通知和公告PDF</p>
            <p>支持: 静态网页、动态渲染、定时任务</p>
        """)
        about_text.setTextFormat(Qt.TextFormat.RichText)
        about_layout.addWidget(about_text)
        
        layout.addWidget(about_group)
        layout.addStretch()
        
        return widget
        
    # ===== 功能方法 =====
    
    def start_crawl(self):
        """开始爬取"""
        urls_file = "urls.csv"
        if not os.path.exists(urls_file):
            QMessageBox.warning(self, "Warning", f"URL file not found: {urls_file}")
            return
            
        # 获取设置
        mode = self.mode_combo.currentText().split(" - ")[0]
        use_dynamic = self.dynamic_checkbox.isChecked()
        output_dir = self.output_dir_edit.text()
        
        # 创建工作线程
        self.worker = CrawlerWorker(urls_file, mode, use_dynamic, output_dir)
        self.worker.progress_signal.connect(self.update_log)
        self.worker.finished_signal.connect(self.crawl_finished)
        
        # 更新UI
        self.start_btn.setEnabled(False)
        self.stop_btn.setEnabled(True)
        self.log_text.clear()
        self.progress_bar.setRange(0, 0)  # 无限进度
        
        # 开始
        self.worker.start()
        self.status_bar.showMessage("Crawling...")
        
    def stop_crawl(self):
        """停止爬取"""
        if hasattr(self, 'worker') and self.worker.isRunning():
            self.worker.terminate()
            self.worker.wait()
            
        self.start_btn.setEnabled(True)
        self.stop_btn.setEnabled(False)
        self.progress_bar.setRange(0, 100)
        self.progress_bar.setValue(0)
        self.status_bar.showMessage("Stopped")
        
    def update_log(self, message):
        """更新日志"""
        self.log_text.append(message)
        # 自动滚动到底部
        scrollbar = self.log_text.verticalScrollBar()
        scrollbar.setValue(scrollbar.maximum())
        
    def crawl_finished(self, success, message):
        """爬取完成"""
        self.start_btn.setEnabled(True)
        self.stop_btn.setEnabled(False)
        self.progress_bar.setRange(0, 100)
        self.progress_bar.setValue(100 if success else 0)
        
        if success:
            self.status_bar.showMessage("Crawl completed successfully")
            QMessageBox.information(self, "Success", "爬取完成！\n\n" + message)
            self.refresh_results()
        else:
            self.status_bar.showMessage("Crawl failed")
            QMessageBox.critical(self, "Error", message)
            
    def open_latest_report(self):
        """打开最新报告"""
        reports_dir = "reports"
        if os.path.exists(reports_dir):
            reports = sorted([f for f in os.listdir(reports_dir) if f.endswith('.html')])
            if reports:
                latest = os.path.join(reports_dir, reports[-1])
                os.startfile(os.path.abspath(latest))
            else:
                QMessageBox.information(self, "Info", "No reports found")
        else:
            QMessageBox.warning(self, "Warning", "Reports directory not found")
            
    def open_pdf_folder(self):
        """打开PDF文件夹"""
        pdf_dirs = ["pdfs/enhanced", "pdfs/competitions", "pdfs"]
        for pdf_dir in pdf_dirs:
            if os.path.exists(pdf_dir):
                os.startfile(os.path.abspath(pdf_dir))
                return
        QMessageBox.warning(self, "Warning", "PDF directory not found")
        
    def load_urls(self):
        """加载网址"""
        if os.path.exists("urls.csv"):
            with open("urls.csv", "r", encoding="utf-8") as f:
                lines = f.readlines()[1:]  # 跳过标题
                self.urls_table.setRowCount(len(lines))
                for i, line in enumerate(lines):
                    parts = line.strip().split(",")
                    for j, part in enumerate(parts[:3]):
                        self.urls_table.setItem(i, j, QTableWidgetItem(part))
                    
    def add_url(self):
        """添加网址"""
        row = self.urls_table.rowCount()
        self.urls_table.insertRow(row)
        
    def import_csv(self):
        """导入CSV"""
        file_path, _ = QFileDialog.getOpenFileName(self, "Import CSV", "", "CSV Files (*.csv)")
        if file_path:
            # 复制到urls.csv
            import shutil
            shutil.copy(file_path, "urls.csv")
            self.load_urls()
            QMessageBox.information(self, "Success", "URLs imported successfully")
            
    def export_csv(self):
        """导出CSV"""
        file_path, _ = QFileDialog.getSaveFileName(self, "Export CSV", "", "CSV Files (*.csv)")
        if file_path:
            import shutil
            shutil.copy("urls.csv", file_path)
            QMessageBox.information(self, "Success", "URLs exported successfully")
            
    def delete_selected_urls(self):
        """删除选中的网址"""
        current_row = self.urls_table.currentRow()
        if current_row >= 0:
            self.urls_table.removeRow(current_row)
            self.save_urls()
            
    def save_urls(self):
        """保存网址"""
        with open("urls.csv", "w", encoding="utf-8") as f:
            f.write("url,name,category\n")
            for row in range(self.urls_table.rowCount()):
                url = self.urls_table.item(row, 0)
                name = self.urls_table.item(row, 1)
                category = self.urls_table.item(row, 2)
                if url:
                    f.write(f"{url.text()},{name.text() if name else ''},{category.text() if category else ''}\n")
                    
    def save_schedule(self):
        """保存定时设置"""
        enabled = self.schedule_checkbox.isChecked()
        period = self.period_combo.currentText()
        interval = self.interval_spin.value()
        
        # 保存到设置
        self.settings.setValue("schedule/enabled", enabled)
        self.settings.setValue("schedule/period", period)
        self.settings.setValue("schedule/interval", interval)
        
        QMessageBox.information(self, "Success", "Schedule settings saved")
        
    def setup_scheduler(self):
        """设置定时任务"""
        # 加载设置
        enabled = self.settings.value("schedule/enabled", False, type=bool)
        if enabled:
            self.schedule_checkbox.setChecked(True)
            
        # 创建定时器
        self.scheduler_timer = QTimer(self)
        self.scheduler_timer.timeout.connect(self.on_scheduled_run)
        
        if enabled:
            interval = self.settings.value("schedule/interval", 24, type=int)
            self.scheduler_timer.start(interval * 3600 * 1000)  # 转换为毫秒
            
    def on_scheduled_run(self):
        """定时运行"""
        if self.schedule_checkbox.isChecked():
            self.start_crawl()
            
    def refresh_results(self):
        """刷新结果"""
        # 加载结果列表
        self.results_table.setRowCount(0)
        
        # 查找输出目录中的结果
        output_dirs = ["output", "pdfs", "reports"]
        results = []
        
        for output_dir in output_dirs:
            if os.path.exists(output_dir):
                for root, dirs, files in os.walk(output_dir):
                    for file in files:
                        if file.endswith('.json'):
                            filepath = os.path.join(root, file)
                            mtime = os.path.getmtime(filepath)
                            results.append((filepath, mtime))
                            
        # 按时间排序
        results.sort(key=lambda x: x[1], reverse=True)
        
        # 添加到表格
        for filepath, mtime in results[:10]:
            row = self.results_table.rowCount()
            self.results_table.insertRow(row)
            
            dt = datetime.fromtimestamp(mtime)
            self.results_table.setItem(row, 0, QTableWidgetItem(dt.strftime("%Y-%m-%d %H:%M")))
            self.results_table.setItem(row, 1, QTableWidgetItem("N/A"))
            self.results_table.setItem(row, 2, QTableWidgetItem("N/A"))
            self.results_table.setItem(row, 3, QTableWidgetItem(os.path.basename(filepath)))
            
    def browse_output_dir(self):
        """浏览输出目录"""
        dir_path = QFileDialog.getExistingDirectory(self, "Select Output Directory")
        if dir_path:
            self.output_dir_edit.setText(dir_path)
            
    def save_log(self):
        """保存日志"""
        file_path, _ = QFileDialog.getSaveFileName(self, "Save Log", "crawler_log.txt", "Text Files (*.txt)")
        if file_path:
            with open(file_path, "w", encoding="utf-8") as f:
                f.write(self.log_text.toPlainText())
            QMessageBox.information(self, "Success", "Log saved successfully")


def main():
    """主函数"""
    app = QApplication(sys.argv)
    
    # 设置应用样式
    app.setStyle("Fusion")
    
    # 创建窗口
    window = MainWindow()
    window.show()
    
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
