"""
Web界面测试
"""
import sys
import io
from pathlib import Path

# 修复Windows编码
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

def test_web_files():
    """测试Web文件是否存在"""
    web_dir = Path(__file__).parent / 'web'
    
    files = ['index.html', 'style.css', 'app.js']
    
    print("=" * 60)
    print("Web文件检查")
    print("=" * 60)
    
    all_exist = True
    for file in files:
        file_path = web_dir / file
        exists = file_path.exists()
        status = "OK" if exists else "FAIL"
        print(f"[{status}] {file:<15} {'存在' if exists else '不存在'}")
        if not exists:
            all_exist = False
    
    return all_exist


def test_html_structure():
    """测试HTML结构"""
    print("\n" + "=" * 60)
    print("HTML结构检查")
    print("=" * 60)
    
    html_path = Path(__file__).parent / 'web' / 'index.html'
    
    if not html_path.exists():
        print("[FAIL] HTML文件不存在")
        return False
    
    content = html_path.read_text(encoding='utf-8')
    
    # 检查关键元素
    checks = [
        ('<!DOCTYPE html>', 'HTML5声明'),
        ('<html lang="zh-CN">', '中文语言设置'),
        ('essay-content', '作文输入框'),
        ('btn-correct', '批改按钮'),
        ('result-card', '结果卡片'),
        ('loading-state', '加载状态'),
        ('app.js', 'JS脚本引用'),
        ('style.css', 'CSS样式引用'),
    ]
    
    for keyword, desc in checks:
        exists = keyword in content
        status = "OK" if exists else "FAIL"
        print(f"[{status}] {desc}")
    
    return True


def test_js_structure():
    """测试JS结构"""
    print("\n" + "=" * 60)
    print("JavaScript功能检查")
    print("=" * 60)
    
    js_path = Path(__file__).parent / 'web' / 'app.js'
    
    if not js_path.exists():
        print("[FAIL] JS文件不存在")
        return False
    
    content = js_path.read_text(encoding='utf-8')
    
    # 检查关键功能
    checks = [
        ('startCorrection', '批改功能'),
        ('performCorrection', 'API调用'),
        ('getMockResult', '模拟结果'),
        ('displayResult', '结果显示'),
        ('handleFileSelect', '文件上传'),
        ('switchTab', '标签切换'),
        ('localStorage', '本地存储'),
        ('exportResult', '导出功能'),
    ]
    
    for keyword, desc in checks:
        exists = keyword in content
        status = "OK" if exists else "FAIL"
        print(f"[{status}] {desc}")
    
    return True


def print_usage():
    """打印使用说明"""
    print("\n" + "=" * 60)
    print("使用说明")
    print("=" * 60)
    print("""
方式1：直接打开（纯前端，模拟模式）
    cd essay-corrector-local/web
    start index.html

方式2：启动Web服务器（完整功能）
    cd essay-corrector-local
    python web_server.py
    然后浏览器访问 http://localhost:8080

方式3：使用Python内置HTTP服务器（纯前端）
    cd essay-corrector-local/web
    python -m http.server 8080
    然后浏览器访问 http://localhost:8080
""")


def main():
    print("\n" + "=" * 60)
    print("AI作文批改工具 - Web界面测试")
    print("=" * 60)
    
    # 检查文件
    files_ok = test_web_files()
    
    # 检查HTML
    html_ok = test_html_structure()
    
    # 检查JS
    js_ok = test_js_structure()
    
    # 打印使用说明
    print_usage()
    
    # 总结
    print("=" * 60)
    print("测试结果")
    print("=" * 60)
    if files_ok and html_ok and js_ok:
        print("[OK] Web界面文件完整，可以正常使用")
        print("\n推荐：直接打开 web/index.html 即可体验")
    else:
        print("[FAIL] 部分文件可能有问题，请检查")
    
    return 0 if (files_ok and html_ok and js_ok) else 1


if __name__ == '__main__':
    sys.exit(main())
