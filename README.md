# Outlook 收信 API

用于 Manus.im 自动注册系统的邮箱验证码读取服务。

## 部署到 Railway 步骤

### 1. 准备 GitHub 仓库
- 在 GitHub 创建新仓库（如 outlook-mail-api）
- 上传以下 3 个文件到仓库根目录：
  - app.py
  - requirements.txt
  - Procfile

### 2. 在 Railway 部署
1. 登录 https://railway.app（用 GitHub 账号）
2. 点击 "New Project" → "Deploy from GitHub repo"
3. 选择您的仓库
4. Railway 会自动检测 Python 并部署

### 3. 获取域名
部署完成后，Railway 会分配一个域名，如：
https://outlook-mail-api.up.railway.app

### 4. 填入 Manus.im
在 Manus.im 的"邮箱收信 API"栏填写：
```
https://您的域名/api/html?type=text&mail=vknnlat20732@outlook.com
```

## 重要配置

在 app.py 中修改您的邮箱和密码：
```python
EMAIL = "vknnlat20732@outlook.com"
PASSWORD = "fc302792"
```

**注意**：如果 Outlook 开启了双重验证，需要去微软账户生成"应用专用密码"代替真实密码。

## API 测试

部署后在浏览器访问：
```
https://您的域名/api/html?type=text&mail=vknnlat20732@outlook.com
```

如果收件箱有未读邮件且包含6位数字验证码，会返回：
```
123456
```
