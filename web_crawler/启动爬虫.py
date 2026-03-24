#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
比赛通知爬虫启动脚本
自动检测并启动GUI界面
"""
import sys
import subprocess
import os


def check_dependencies():
    """检查依赖是否安装"""
    try:
        import PyQt6
        return True
    except ImportError:
        return False


def install_dependencies():
    """安装依赖"""
    print("正在安装依赖...")
    subprocess.check_call([
        sys.executable, "-m", "pip", "install", "-r", "requirements_gui.txt"
    ])
    print("依赖安装完成！")


def main():
    """主函数"""
    print("=" * 60)
    print("比赛通知爬虫 - 启动器")
    print("=" * 60)
    
    # 检查依赖
    if not check_dependencies():
        print("\n检测到依赖未安装，正在自动安装...")
        try:
            install_dependencies()
        except Exception as e:
            print(f"安装失败: {e}")
            print("请手动运行: pip install -r requirements_gui.txt")
            input("\n按回车键退出...")
            return
    
    # 启动GUI
    print("\n正在启动GUI界面...")
    try:
        import app_gui
        app_gui.main()
    except Exception as e:
        print(f"启动失败: {e}")
        input("\n按回车键退出...")


if __name__ == "__main__":
    main()
