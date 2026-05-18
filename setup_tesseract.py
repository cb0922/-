#!/usr/bin/env python3
"""
Tesseract OCR 配置工具
检查安装并添加到PATH
"""
import os
import sys
import io
import subprocess
from pathlib import Path
import winreg

# 修复Windows编码
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

def check_tesseract():
    """检查Tesseract是否已安装"""
    possible_paths = [
        r'C:\Program Files\Tesseract-OCR\tesseract.exe',
        r'C:\Program Files (x86)\Tesseract-OCR\tesseract.exe',
    ]
    
    for path in possible_paths:
        if os.path.exists(path):
            return path
    
    return None

def check_in_path(tesseract_path):
    """检查是否已在PATH中"""
    path_dir = os.path.dirname(tesseract_path)
    current_path = os.environ.get('PATH', '')
    return path_dir.lower() in current_path.lower()

def add_to_path(tesseract_path):
    """添加到系统PATH（需要管理员权限）"""
    path_dir = os.path.dirname(tesseract_path)
    
    try:
        # 打开系统环境变量注册表
        key = winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, 
                            r'SYSTEM\CurrentControlSet\Control\Session Manager\Environment',
                            0, winreg.KEY_ALL_ACCESS)
        
        # 读取当前PATH
        current_path, _ = winreg.QueryValueEx(key, 'PATH')
        
        # 检查是否已存在
        if path_dir.lower() in current_path.lower():
            print("[OK] Tesseract 已在 PATH 中")
            winreg.CloseKey(key)
            return True
        
        # 添加新路径
        new_path = current_path + ';' + path_dir
        winreg.SetValueEx(key, 'PATH', 0, winreg.REG_EXPAND_SZ, new_path)
        winreg.CloseKey(key)
        
        # 通知系统环境变量已更改
        subprocess.run(['setx', '/M', 'PATH', new_path], capture_output=True)
        
        print("[OK] 成功添加到系统 PATH")
        return True
        
    except PermissionError:
        print("[错误] 需要管理员权限")
        print("请右键点击命令提示符，选择'以管理员身份运行'")
        return False
    except Exception as e:
        print(f"[错误] 添加失败: {e}")
        return False

def verify_tesseract(tesseract_path):
    """验证Tesseract是否可用"""
    try:
        result = subprocess.run([tesseract_path, '--version'], 
                              capture_output=True, text=True)
        if result.returncode == 0:
            print("\n[OK] Tesseract 版本信息:")
            print(result.stdout)
            return True
    except Exception as e:
        print(f"[错误] 验证失败: {e}")
    return False

def check_languages(tesseract_path):
    """检查语言包"""
    try:
        result = subprocess.run([tesseract_path, '--list-langs'], 
                              capture_output=True, text=True)
        if result.returncode == 0:
            print("[OK] 可用语言包:")
            langs = result.stdout.strip().split('\n')[1:]  # 跳过第一行
            for lang in langs:
                if lang.strip():
                    print(f"  - {lang}")
            
            if 'chi_sim' in result.stdout:
                print("\n[OK] 中文语言包 (chi_sim) 已安装")
            else:
                print("\n[!] 警告: 未找到中文语言包 (chi_sim)")
                print("    请重新安装Tesseract并勾选 Chinese (Simplified)")
    except Exception as e:
        print(f"[错误] 检查语言包失败: {e}")

def main():
    print("=" * 60)
    print("Tesseract OCR 配置工具")
    print("=" * 60)
    print()
    
    # 检查是否已安装
    tesseract_path = check_tesseract()
    
    if not tesseract_path:
        print("[错误] 未找到 Tesseract-OCR")
        print()
        print("请按以下步骤安装:")
        print("1. 访问 https://github.com/UB-Mannheim/tesseract/wiki")
        print("2. 下载 tesseract-ocr-w64-setup-5.3.3.20231005.exe")
        print("3. 运行安装程序，勾选 Chinese (Simplified) 语言包")
        print("4. 重新运行此脚本")
        print()
        input("按回车键退出...")
        return 1
    
    print(f"[OK] 找到 Tesseract: {tesseract_path}")
    print()
    
    # 检查是否在PATH中
    if check_in_path(tesseract_path):
        print("[OK] Tesseract 已在系统 PATH 中")
    else:
        print("[*] Tesseract 不在 PATH 中，正在添加...")
        if not add_to_path(tesseract_path):
            print()
            input("按回车键退出...")
            return 1
    
    print()
    
    # 验证安装
    if verify_tesseract(tesseract_path):
        check_languages(tesseract_path)
        
        print()
        print("=" * 60)
        print("[OK] Tesseract 配置成功！")
        print("=" * 60)
        print()
        print("现在可以启动Web服务器了:")
        print("  python web_server.py")
        print()
        print("注意: 如果之前打开了命令提示符或IDE，请重启它以加载新PATH")
    else:
        print("[错误] Tesseract 验证失败")
    
    print()
    input("按回车键退出...")
    return 0

if __name__ == '__main__':
    sys.exit(main())
