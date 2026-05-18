#!/usr/bin/env python3
"""
AI作文批改工具 - 本地版 MVP
主程序入口
"""
import sys
import os

# 检查Python版本
if sys.version_info < (3, 9):
    print("错误: 需要Python 3.9或更高版本")
    sys.exit(1)


def check_dependencies():
    """检查必要的依赖"""
    missing = []
    
    try:
        import tkinter
    except ImportError:
        missing.append("tkinter (Python标准库，可能需要单独安装)")
    
    try:
        import paddle
    except ImportError:
        missing.append("paddlepaddle (pip install paddlepaddle)")
    
    try:
        import paddleocr
    except ImportError:
        missing.append("paddleocr (pip install paddleocr)")
    
    try:
        import openai
    except ImportError:
        missing.append("openai (pip install openai)")
    
    try:
        import PIL
    except ImportError:
        missing.append("pillow (pip install pillow)")
    
    if missing:
        print("=" * 60)
        print("缺少以下依赖，请先安装:")
        print("=" * 60)
        for dep in missing:
            print(f"  - {dep}")
        print("=" * 60)
        print("\n安装命令:")
        print("  pip install -r requirements.txt")
        print("\nWindows用户安装PaddlePaddle CPU版:")
        print("  pip install paddlepaddle -i https://pypi.tuna.tsinghua.edu.cn/simple")
        return False
    
    return True


def main():
    """主函数"""
    print("=" * 60)
    print("AI作文批改工具 - 本地版 MVP")
    print("=" * 60)
    
    # 检查依赖
    if not check_dependencies():
        input("\n按回车键退出...")
        sys.exit(1)
    
    print("\n依赖检查通过！")
    print("正在启动GUI界面...\n")
    
    # 导入并启动GUI
    try:
        from gui import main as gui_main
        gui_main()
    except Exception as e:
        print(f"启动失败: {e}")
        import traceback
        traceback.print_exc()
        input("\n按回车键退出...")


if __name__ == "__main__":
    main()
