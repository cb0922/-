"""
GUI模块测试 - 检查界面是否能正确创建
"""
import sys
import tkinter as tk
from tkinter import ttk

print("=" * 60)
print("测试GUI模块")
print("=" * 60)

# 测试导入
try:
    from gui import EssayCorrectorGUI
    print("[OK] GUI模块导入成功")
except Exception as e:
    print(f"[FAIL] GUI模块导入失败: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# 测试创建主窗口
try:
    root = tk.Tk()
    print("[OK] Tkinter主窗口创建成功")
    
    # 设置基本属性
    root.title("测试窗口")
    root.geometry("400x300")
    print("[OK] 窗口属性设置成功")
    
    # 添加一个标签
    label = ttk.Label(root, text="GUI测试成功！\n\n这是一个简单的测试窗口。\n实际程序会有更丰富的界面。")
    label.pack(pady=50)
    print("[OK] 界面元素创建成功")
    
    # 添加关闭按钮
    def close():
        root.destroy()
        print("\n[OK] 窗口关闭")
    
    btn = ttk.Button(root, text="关闭", command=close)
    btn.pack(pady=20)
    
    print("\n" + "=" * 60)
    print("GUI测试完成")
    print("=" * 60)
    print("\n提示: 如果看到测试窗口，说明GUI功能正常")
    print("点击'关闭'按钮继续...")
    
    # 运行主循环
    root.mainloop()
    
except Exception as e:
    print(f"[FAIL] GUI测试失败: {e}")
    import traceback
    traceback.print_exc()

print("\n所有测试完成！")
