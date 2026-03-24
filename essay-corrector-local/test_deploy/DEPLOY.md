# 腾讯云服务器部署指南

## 1. 服务器准备

### 购买/登录腾讯云服务器
- 推荐配置：1核2G内存，带宽1Mbps以上
- 系统：Ubuntu 20.04/22.04 LTS 或 CentOS 7/8

### 连接服务器
```bash
# Windows 用 PowerShell 或 CMD
ssh root@你的服务器IP

# 或使用腾讯云控制台登录
```

## 2. 安装依赖

```bash
# 更新系统
apt update && apt upgrade -y

# 安装 Python3 和 pip
apt install -y python3 python3-pip

# 安装 git（可选）
apt install -y git
```

## 3. 上传代码

### 方式一：用 SCP 上传（推荐）
在**本地电脑**上运行：
```bash
# 打包项目
cd C:\Users\Administrator\kim
zip -r essay-corrector.zip essay-corrector-local

# 上传到服务器（用 PowerShell）
scp essay-corrector.zip root@你的服务器IP:/root/
```

### 方式二：用 Git
```bash
# 在服务器上
git clone https://github.com/你的仓库/essay-corrector.git
```

### 方式三：直接复制文件
用 WinSCP 或 FileZilla 连接到服务器，上传文件。

## 4. 解压并配置

```bash
# 连接服务器
ssh root@你的服务器IP

# 解压
cd /root
unzip essay-corrector.zip
cd essay-corrector-local

# 安装 Python 依赖
pip3 install -r requirements.txt

# 创建环境变量文件
nano .env
```

编辑 `.env` 文件，填入你的 API Key：
```
BAIDU_API_KEY=你的百度API Key
BAIDU_SECRET_KEY=你的百度Secret Key
KIMI_API_KEY=你的Kimi API Key
```

按 `Ctrl+X`，然后 `Y`，然后回车保存。

## 5. 启动服务

### 测试启动
```bash
python3 run_baidu_fixed.py
```

看到 "服务器启动中..." 就说明成功了。

按 `Ctrl+C` 停止。

### 后台运行（推荐）
```bash
# 安装 screen
apt install -y screen

# 创建新会话
screen -S essay

# 启动服务
python3 run_baidu_fixed.py
```

按 `Ctrl+A` 然后 `D` 退出会话（服务继续运行）。

```bash
# 重新进入会话
screen -r essay

# 查看所有会话
screen -ls
```

## 6. 配置防火墙

```bash
# 开放 8080 端口
ufw allow 8080/tcp
ufw enable
```

或在腾讯云控制台 > 安全组 > 入站规则，添加：
- 协议：TCP
- 端口：8080
- 来源：0.0.0.0/0

## 7. 访问服务

浏览器访问：
```
http://你的服务器IP:8080
```

## 8. 使用域名（可选）

### 购买域名并解析到服务器IP

### 安装 Nginx
```bash
apt install -y nginx
```

### 配置 Nginx
```bash
nano /etc/nginx/sites-available/essay
```

写入：
```nginx
server {
    listen 80;
    server_name 你的域名.com;

    location / {
        proxy_pass http://127.0.0.1:8080;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

启用配置：
```bash
ln -s /etc/nginx/sites-available/essay /etc/nginx/sites-enabled/
nginx -t
systemctl restart nginx
```

### 配置 HTTPS（推荐）
```bash
apt install -y certbot python3-certbot-nginx
certbot --nginx -d 你的域名.com
```

## 9. 开机自启（可选）

创建服务文件：
```bash
nano /etc/systemd/system/essay.service
```

写入：
```ini
[Unit]
Description=Essay Corrector Service
After=network.target

[Service]
Type=simple
User=root
WorkingDirectory=/root/essay-corrector-local
ExecStart=/usr/bin/python3 run_baidu_fixed.py
Restart=always

[Install]
WantedBy=multi-user.target
```

启用服务：
```bash
systemctl daemon-reload
systemctl enable essay
systemctl start essay
systemctl status essay
```

## 10. 更新代码

```bash
cd /root/essay-corrector-local
git pull  # 如果用git
# 或重新上传文件

# 重启服务
systemctl restart essay
```

---

## 快速检查清单

- [ ] 服务器已购买，有公网IP
- [ ] 已连接服务器
- [ ] Python3 和 pip 已安装
- [ ] 代码已上传到服务器
- [ ] 依赖已安装 (`pip3 install -r requirements.txt`)
- [ ] `.env` 文件已配置
- [ ] 服务已启动
- [ ] 防火墙/安全组已开放 8080 端口
- [ ] 浏览器能访问 `http://服务器IP:8080`

---

## 常见问题

### Q: 启动时报错 "ModuleNotFoundError"
A: 运行 `pip3 install -r requirements.txt` 安装依赖

### Q: 无法访问网站
A: 检查：
1. 服务是否运行 (`screen -r essay` 或 `systemctl status essay`)
2. 防火墙是否开放 8080 端口
3. 腾讯云安全组是否允许 8080 端口

### Q: 百度OCR认证失败
A: 检查 `.env` 文件中的 API Key 是否正确

### Q: 如何查看日志
A: 
```bash
# 如果是 screen 方式
screen -r essay

# 如果是 systemd 方式
journalctl -u essay -f
```
