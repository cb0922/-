# 百度OCR配置说明

## 1. 注册百度智能云账号

访问：https://cloud.baidu.com/

## 2. 创建OCR应用

1. 登录后进入控制台
2. 选择"文字识别"服务
3. 点击"创建应用"
4. 填写应用名称（如"作文批改"）
5. 选择"通用文字识别（高精度版）"
6. 创建完成后获取 API Key 和 Secret Key

## 3. 配置API Key

编辑 `.env` 文件，添加：

```env
# 百度OCR API
BAIDU_API_KEY=你的API Key
BAIDU_SECRET_KEY=你的Secret Key

# Kimi API（已有的配置）
KIMI_API_KEY=sk-...
```

## 4. 启动服务器

```bash
cd essay-corrector-local
python run_baidu.py
```

## 5. 使用

浏览器访问：http://localhost:8080

上传图片即可使用百度OCR进行识别。

## 注意事项

- 百度OCR有免费额度（每月50000次），超出后需要付费
- 识别效果比本地Tesseract好很多，特别是手写体
- 需要联网使用
