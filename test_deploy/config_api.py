#!/usr/bin/env python3
"""
API Key配置工具
"""
import os
import sys
import io
from pathlib import Path

# 修复Windows编码
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

def main():
    print("=" * 60)
    print("Kimi API Key 配置工具")
    print("=" * 60)
    print()
    print("请访问 https://platform.moonshot.cn/ 获取API Key")
    print()
    
    # 检查现有配置
    env_path = Path(__file__).parent / '.env'
    current_key = ""
    
    if env_path.exists():
        with open(env_path, 'r', encoding='utf-8') as f:
            for line in f:
                if line.startswith('KIMI_API_KEY='):
                    current_key = line.strip().split('=', 1)[1]
                    break
    
    if current_key:
        print(f"当前API Key: {current_key[:10]}...{current_key[-4:]}")
        print()
    
    # 输入新Key
    print("请输入你的Kimi API Key (以sk-开头):")
    print("直接回车保持现有配置")
    print()
    
    try:
        new_key = input("> ").strip()
    except KeyboardInterrupt:
        print("\n\n取消配置")
        return
    
    if not new_key:
        if current_key:
            print("\n保持现有配置")
        else:
            print("\n未输入API Key，保持模拟模式")
        return
    
    # 验证格式
    if not new_key.startswith('sk-'):
        print("\n[错误] API Key格式不正确，应以 'sk-' 开头")
        return
    
    # 保存配置
    try:
        with open(env_path, 'w', encoding='utf-8') as f:
            f.write(f"# Kimi API Key\n")
            f.write(f"# 请访问 https://platform.moonshot.cn/ 获取API Key\n")
            f.write(f"KIMI_API_KEY={new_key}\n")
        
        print()
        print("=" * 60)
        print("[OK] API Key配置成功！")
        print("=" * 60)
        print()
        print(f"保存位置: {env_path}")
        print(f"Key前缀: {new_key[:15]}...")
        print()
        print("现在可以启动Web服务器使用真实AI批改了:")
        print("  python web_server.py")
        print()
        
    except Exception as e:
        print(f"\n[错误] 保存失败: {e}")

if __name__ == '__main__':
    main()
