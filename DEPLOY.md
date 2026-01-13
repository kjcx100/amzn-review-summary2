# 部署指南

本项目支持多种部署方式，包括本地运行、Vercel、Railway、Render等云平台。

## 📦 部署选项对比

| 平台 | 优点 | 缺点 | 适合场景 |
|------|------|------|---------|
| **Vercel** | 免费、快速、自动HTTPS | Serverless限制、文件不持久 | 个人项目、演示 |
| **Railway** | 简单、支持持久存储 | 免费额度有限 | 小型生产环境 |
| **Render** | 免费计划、持久存储 | 冷启动慢 | 个人/小团队 |
| **本地** | 完全控制、无限制 | 需要服务器维护 | 开发测试 |

---

## 🚀 方式1: Vercel部署（推荐用于演示）

### 特点
- ✅ 完全免费
- ✅ 自动HTTPS和CDN
- ✅ Git集成，自动部署
- ⚠️ 文件不会持久保存（Serverless特性）
- ⚠️ 每次请求10秒超时限制

### 部署步骤

#### 1. 准备工作
```bash
# 确保项目已推送到GitHub
git init
git add .
git commit -m "Initial commit"
git remote add origin <your-github-repo-url>
git push -u origin main
```

#### 2. 在Vercel部署

**方式A: 通过Vercel网站（推荐）**
1. 访问 [vercel.com](https://vercel.com)
2. 使用GitHub账号登录
3. 点击 "New Project"
4. 导入你的GitHub仓库
5. Vercel会自动检测配置
6. 添加环境变量（重要！）：
   - `AI_API_URL`: 你的AI API地址
   - `AI_API_KEY`: 你的API密钥
   - `AI_MODEL`: 模型名称（如 gpt-3.5-turbo）
7. 点击 "Deploy"

**方式B: 通过CLI**
```bash
# 安装Vercel CLI
npm i -g vercel

# 登录
vercel login

# 部署
vercel

# 添加环境变量
vercel env add AI_API_KEY
vercel env add AI_API_URL
vercel env add AI_MODEL
```

#### 3. 配置环境变量

在Vercel项目设置中添加：
- **AI_API_KEY**: 你的OpenAI或其他AI服务的API密钥
- **AI_API_URL**: `https://api.openai.com/v1/chat/completions`（或其他API地址）
- **AI_MODEL**: `gpt-3.5-turbo`（或其他模型）

#### 4. 访问应用

部署成功后，Vercel会提供一个URL，如：
```
https://your-project.vercel.app
```

### Vercel注意事项

⚠️ **重要限制**：
1. **文件不持久**: 上传的Excel和生成的Markdown不会保存到下次请求
2. **超时限制**: 每个请求最多10秒（Hobby计划）
3. **冷启动**: 如果长时间没有请求，首次访问可能较慢

💡 **解决方案**：
- Markdown内容在前端展示，用户可以手动复制保存
- 如需持久存储，考虑集成云存储（如AWS S3、Cloudinary）

---

## 🚂 方式2: Railway部署

### 特点
- ✅ 支持持久存储
- ✅ 简单易用
- ✅ 自动HTTPS
- ⚠️ 免费计划有使用限制

### 部署步骤

1. 访问 [railway.app](https://railway.app)
2. 使用GitHub账号登录
3. 点击 "New Project" → "Deploy from GitHub repo"
4. 选择你的仓库
5. 添加环境变量：
   - `AI_API_KEY`
   - `AI_API_URL`
   - `AI_MODEL`
6. Railway会自动检测并部署

### Railway配置

创建 `railway.json`:
```json
{
  "$schema": "https://railway.app/railway.schema.json",
  "build": {
    "builder": "NIXPACKS"
  },
  "deploy": {
    "startCommand": "python app.py",
    "restartPolicyType": "ON_FAILURE",
    "restartPolicyMaxRetries": 10
  }
}
```

---

## 🎨 方式3: Render部署

### 部署步骤

1. 访问 [render.com](https://render.com)
2. 创建新的 "Web Service"
3. 连接GitHub仓库
4. 配置：
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `python app.py`
5. 添加环境变量
6. 点击 "Create Web Service"

---

## 💻 方式4: 本地运行（开发）

### 运行步骤

```bash
# 1. 克隆项目
git clone <your-repo>
cd amzn-review-summary2

# 2. 创建虚拟环境
python -m venv .venv

# Windows激活
.venv\Scripts\activate

# macOS/Linux激活
source .venv/bin/activate

# 3. 安装依赖
pip install -r requirements.txt

# 4. 配置API密钥
# 编辑app.py，修改AI_API_CONFIG

# 5. 运行
python app.py
```

访问: http://localhost:5000

---

## 🔧 环境变量说明

| 变量名 | 说明 | 示例 |
|--------|------|------|
| `AI_API_KEY` | AI服务API密钥 | `sk-xxx...` |
| `AI_API_URL` | AI API地址 | `https://api.openai.com/v1/chat/completions` |
| `AI_MODEL` | 使用的模型 | `gpt-3.5-turbo` |

### 支持的AI服务

**OpenAI**:
```
AI_API_URL=https://api.openai.com/v1/chat/completions
AI_MODEL=gpt-3.5-turbo
```

**智谱AI (ChatGLM)**:
```
AI_API_URL=https://open.bigmodel.cn/api/paas/v4/chat/completions
AI_MODEL=glm-4
```

**Azure OpenAI**:
```
AI_API_URL=https://your-resource.openai.azure.com/openai/deployments/your-deployment/chat/completions?api-version=2024-02-15-preview
AI_MODEL=gpt-35-turbo
```

---

## 🌐 添加自定义域名

### Vercel添加域名

#### 1. 在Vercel控制台操作
1. 进入项目 → Settings → Domains
2. 输入你的域名（如 `example.com` 或 `app.example.com`）
3. 点击 "Add"
4. Vercel会显示需要配置的DNS记录

#### 2. 配置DNS记录

**方式A: 使用A记录（推荐用于根域名）**
```
类型: A
名称: @ (或留空)
值: 76.76.21.21
```

**方式B: 使用CNAME记录（推荐用于子域名）**
```
类型: CNAME
名称: www (或其他子域名如 app)
值: cname.vercel-dns.com
```

#### 3. 等待DNS生效
- 通常需要几分钟到48小时
- Vercel会自动配置SSL证书

#### 4. 添加多个域名
可以同时添加多个域名，并设置主域名：
- `example.com` (主域名)
- `www.example.com` (自动重定向到主域名)

---

### Railway添加域名

1. 进入项目 → Settings → Domains
2. 点击 "Custom Domain"
3. 输入域名（如 `app.example.com`）
4. 在DNS提供商添加CNAME记录：
   ```
   类型: CNAME
   名称: app (或其他子域名)
   值: <your-project>.up.railway.app
   ```
5. 等待DNS生效，Railway会自动配置SSL

---

### Render添加域名

1. 进入Web Service → Settings → Custom Domains
2. 点击 "Add Custom Domain"
3. 输入域名
4. 在DNS提供商添加记录：

**使用CNAME（推荐）**:
```
类型: CNAME
名称: @ 或 www
值: <your-app>.onrender.com
```

**或使用A记录**:
```
类型: A
名称: @
值: (Render会提供IP地址)
```

5. Render会自动配置Let's Encrypt SSL证书

---

### DNS配置常见问题

#### Q: 域名在哪里购买？
A: 推荐的域名注册商：
- **Cloudflare** (便宜，功能强大)
- **Namecheap** (性价比高)
- **GoDaddy** (知名品牌)
- **阿里云/腾讯云** (国内用户)

#### Q: DNS记录不生效？
A: 检查以下几点：
1. 等待足够时间（最多48小时）
2. 清除DNS缓存：`ipconfig /flushdns` (Windows) 或 `sudo dscacheutil -flushcache` (Mac)
3. 使用DNS检查工具：[whatsmydns.net](https://www.whatsmydns.net)
4. 确保记录类型和值正确

#### Q: 同时使用根域名和www？
A: 最佳实践：
```
# 根域名使用A记录
@ A 76.76.21.21

# www使用CNAME指向根域名
www CNAME example.com
```
然后在平台设置中将两个域名都添加，选择一个作为主域名。

#### Q: 如何强制HTTPS？
A: 所有推荐的平台（Vercel/Railway/Render）都会自动配置HTTPS并强制重定向。

---

### 域名配置示例

假设你的域名是 `myreview.com`：

**Vercel完整配置**:
1. 在Vercel添加两个域名：
   - `myreview.com` (设为主域名)
   - `www.myreview.com`

2. DNS配置：
   ```
   @ A 76.76.21.21
   www CNAME cname.vercel-dns.com
   ```

3. 访问：
   - https://myreview.com ✅
   - https://www.myreview.com → 自动跳转到 https://myreview.com

---

## 📊 部署后测试

1. 访问应用首页
2. 上传 `reviews-test.xlsx` 测试文件
3. 查看数据展示是否正常
4. 点击"开始AI分析"测试API集成
5. 检查分析结果是否正确

---

## 🐛 常见问题

### Q: Vercel部署后文件上传失败？
A: Vercel是Serverless环境，不支持本地文件存储。当前实现已改为从内存读取，不保存到磁盘。

### Q: AI分析超时？
A: Vercel免费计划限制10秒。如果分析内容过多，考虑：
- 减少分析的评论数量
- 使用Railway或Render（无超时限制）
- 升级Vercel Pro计划

### Q: API密钥安全吗？
A: 使用环境变量存储，不会暴露在前端代码中。确保：
- 不要将API密钥提交到Git
- 在平台的环境变量设置中配置

### Q: 如何添加持久存储？
A: 可以集成云存储服务：
- AWS S3
- Cloudinary
- Vercel Blob Storage

---

## 📚 更多资源

- [Vercel文档](https://vercel.com/docs)
- [Railway文档](https://docs.railway.app)
- [Render文档](https://render.com/docs)
- [Flask部署指南](https://flask.palletsprojects.com/en/latest/deploying/)

---

## 🆘 需要帮助？

如果遇到部署问题：
1. 检查环境变量是否正确配置
2. 查看平台的部署日志
3. 确认Python版本兼容性（推荐3.9+）
4. 提Issue到GitHub仓库
