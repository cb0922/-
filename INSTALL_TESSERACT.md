# Tesseract-OCR 安装指南

## Windows 安装步骤

### 方法1：自动安装（推荐）

1. **以管理员身份打开 PowerShell**
   - 按 `Win + X`
   - 选择 "Windows PowerShell (管理员)"

2. **运行安装脚本**
   ```powershell
   cd essay-corrector-local
   .\install_tesseract.ps1
   ```

3. **按照向导完成安装**
   - 选择安装路径（建议默认）
   - **重要**：勾选 "Chinese (Simplified)" 语言包

4. **重启终端**

### 方法2：手动安装

1. **下载安装程序**
   - 访问：https://github.com/UB-Mannheim/tesseract/wiki
   - 下载：`tesseract-ocr-w64-setup-5.3.3.20231005.exe`

2. **运行安装**
   - 双击安装程序
   - 选择安装路径（建议默认 `C:\Program Files\Tesseract-OCR`）
   - **重要**：安装时勾选 "Chinese (Simplified)" 语言包

3. **添加到PATH**
   - 打开 "系统属性" → "环境变量"
   - 编辑 "Path" 变量
   - 添加：`C:\Program Files\Tesseract-OCR`

4. **验证安装**
   ```cmd
   tesseract --version
   ```

## 验证安装

安装完成后，运行以下命令验证：

```bash
# 检查Tesseract版本
tesseract --version

# 检查中文语言包
tesseract --list-langs
# 应该包含: chi_sim
```

## 配置Python

Python库已安装，无需额外配置：

```bash
pip install pytesseract
```

## 测试OCR

```python
from ocr_module import EssayOCR

ocr = EssayOCR()
print(f"OCR可用: {ocr.is_available()}")

# 识别图片
text, details = ocr.recognize_image("test.jpg")
print(text)
```

## 常见问题

### Q: 提示 "tesseract is not installed or it's not in your PATH"

A: 
1. 确认Tesseract已安装
2. 确认安装路径已添加到系统PATH
3. 重启终端或IDE

### Q: 中文识别效果差

A:
1. 确认安装时勾选了 "Chinese (Simplified)" 语言包
2. 检查语言包文件是否存在：`C:\Program Files\Tesseract-OCR\tessdata\chi_sim.traineddata`

### Q: 图片识别报错

A:
1. 确认图片格式支持（JPG、PNG、BMP、TIFF）
2. 确认图片清晰度足够（建议300dpi以上）
3. 确认图片没有过度倾斜

## 下一步

安装完成后，启动Web服务器：

```bash
cd essay-corrector-local
python web_server.py
```

然后访问 http://localhost:8080 使用作文批改工具
