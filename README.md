# 亚马逊评论分析系统

一个功能强大的Web应用，用于分析亚马逊产品评论，提取关键信息，并通过AI生成深度分析报告。

## 功能特性

### 1. Excel数据处理
- 📁 支持上传.xlsx和.xls格式的Excel文件
- 🔍 自动识别星级、内容、翻译等列
- 💾 生成格式化的Markdown文档
- 🎨 美观的数据展示界面

### 2. AI智能分析
- ⭐ 5星好评内容总结
- ⚠️ 1-2星差评内容分析
- 🎯 产品痛点识别和改进建议
- 🤖 支持多种AI模型（OpenAI、智谱AI等）

### 3. 数据可视化
- 📊 星级分布统计
- 📋 分类展示评论内容
- 💬 原文与翻译对照显示
- 🎨 现代化、响应式界面

## 快速开始

### 本地运行

#### 1. 安装依赖

```bash
pip install -r requirements.txt
```

#### 2. 配置AI API

在运行应用前，需要配置大模型API。有两种方式：

**方式1：在代码中配置（app.py）**
```python
AI_API_CONFIG = {
    'api_url': 'https://api.openai.com/v1/chat/completions',
    'api_key': 'your-api-key-here',
    'model': 'gpt-3.5-turbo'
}
```

**方式2：在Web界面配置**
- 运行应用后，点击右下角的 "⚙️ API配置" 按钮
- 输入API地址、密钥和模型名称

**方式3：环境变量配置（云端部署）**
- 设置环境变量：`AI_API_KEY`, `AI_API_URL`, `AI_MODEL`
- 适用于Vercel、Railway等平台

#### 3. 运行应用

```bash
python app.py
```

应用将在 http://localhost:5000 启动

## 📖 使用步骤

### 第一步：启动应用

```bash
python app.py
```

应用将在 http://localhost:5000 启动

### 第二步：配置AI API（首次使用必须）

1. 打开浏览器访问 http://localhost:5000
2. 点击右下角的 **⚙️ API配置** 按钮
3. 填入你的API信息：
   - **API地址**: 如 `https://api.openai.com/v1/chat/completions`
   - **API密钥**: 你的API Key（如 `sk-xxx...`）
   - **模型**: 如 `gpt-3.5-turbo` 或 `glm-4`
4. 点击 **保存**

💡 **提示**：如果没有API密钥，可以：
- OpenAI: 访问 [platform.openai.com](https://platform.openai.com/api-keys)
- 智谱AI: 访问 [open.bigmodel.cn](https://open.bigmodel.cn/)
- 或使用其他兼容OpenAI API的服务

### 第三步：上传Excel文件

1. **使用测试文件**（推荐初次使用）
   - 在项目目录找到 `reviews-test.xlsx`
   - 拖拽到上传区域，或点击上传区域选择文件

2. **准备自己的Excel文件**
   - 确保包含以下列（列名可以是中文或英文）：
     - **星级** (Rating/Star): 1-5的数字
     - **内容** (Content/Review): 评论原文
     - **翻译** (Translation): 中文翻译
   - 参考 `reviews-test.xlsx` 的格式

3. 点击 **上传并分析** 按钮

### 第四步：查看评论数据

上传成功后，页面会显示：
- ✅ 成功消息提示
- 📊 **统计卡片**：显示总评论数和各星级数量
- 💬 **评论详情**：以卡片形式展示所有评论
  - 每条评论包含星级、原文、翻译
  - 按星级分组和排序
- 💾 **自动生成Markdown**：保存在 `output/` 目录

### 第五步：AI智能分析

1. 在评论数据下方，点击 **🤖 开始AI分析** 按钮
2. 等待分析完成（通常需要10-30秒）
   - 看到加载动画表示正在处理
   - 分析内容较多时可能需要更长时间
3. 查看分析结果：
   - **⭐ 5星好评主要内容**：用户最满意的方面
   - **⚠️ 1-2星差评主要内容**：用户不满意的方面
   - **🎯 产品痛点与改进建议**：基于好评差评的深度分析

### 第六步：保存和导出结果

1. **Markdown文档**：
   - 自动保存在 `output/` 目录
   - 文件名格式：`reviews_YYYYMMDD_HHMMSS.md`
   - 包含完整的评论数据，按星级分组

2. **AI分析结果**：
   - 在页面上直接显示
   - 可以手动复制粘贴保存
   - 建议截图或复制到文档中

3. **数据统计**：
   - 页面显示的统计卡片可以截图保存
   - 用于报告或演示

---

## 💡 使用技巧

### Excel准备技巧

1. **列名灵活**：系统会自动识别包含以下关键词的列
   - 星级：`星`、`rating`、`star`
   - 内容：`内容`、`content`、`review`
   - 翻译：`翻译`、`translation`

2. **数据清洗**：
   - 删除空行和无效数据
   - 确保星级是1-5的数字
   - 建议至少有15-20条评论才能获得有意义的分析

3. **多平台评论**：
   - 除了亚马逊，也适用于淘宝、京东等平台评论
   - 只需整理成相同的Excel格式即可

### AI分析优化

1. **选择合适的模型**：
   - `gpt-3.5-turbo`：速度快，成本低，适合日常使用
   - `gpt-4`：分析更深入，但速度慢成本高
   - `glm-4`：国内访问快，中文理解好

2. **评论数量**：
   - 系统会自动限制分析的评论数量（前50条）
   - 如果评论太多，建议预先筛选重点评论

3. **多次分析**：
   - 可以针对不同星级重复分析
   - 调整提示词获得不同角度的洞察

### 云端部署使用

如果部署到Vercel等平台：
- ⚠️ 上传的文件和生成的Markdown不会持久保存
- 💡 建议在浏览器中直接复制保存分析结果
- 📧 或将结果发送到邮箱备份

## Excel文件格式要求

Excel文件应包含以下列（列名可以是中文或英文）：

| 列名示例 | 说明 |
|---------|------|
| 星级 / Rating / Star | 1-5的数字或"5星"这样的文本 |
| 内容 / Content / Review | 评论原文 |
| 翻译 / Translation | 评论的中文翻译 |

示例：
```
星级  |  内容                    |  翻译
5     |  Great product!         |  很棒的产品！
2     |  Not satisfied          |  不满意
```

## 支持的AI模型

### OpenAI
```python
api_url: 'https://api.openai.com/v1/chat/completions'
model: 'gpt-3.5-turbo' 或 'gpt-4'
```

### 智谱AI (ChatGLM)
```python
api_url: 'https://open.bigmodel.cn/api/paas/v4/chat/completions'
model: 'glm-4' 或 'glm-3-turbo'
```

### 其他兼容OpenAI API的服务
只需将api_url替换为相应服务的地址即可

## 项目结构

```
amzn-review-summary2/
├── app.py                  # Flask后端应用
├── templates/
│   └── index.html         # 前端页面
├── uploads/               # 上传文件目录（自动创建）
├── output/                # Markdown输出目录（自动创建）
├── requirements.txt       # Python依赖
├── README.md             # 项目文档
└── prompt.txt            # 需求文档
```

## 技术栈

- **后端**: Flask 3.0
- **Excel处理**: openpyxl 3.1
- **HTTP请求**: requests 2.31
- **前端**: 原生HTML/CSS/JavaScript
- **UI设计**: 渐变色 + 现代卡片式布局

## 注意事项

1. **API密钥安全**
   - 不要将API密钥提交到Git仓库
   - 生产环境建议使用环境变量

2. **文件大小限制**
   - 默认限制为16MB
   - 可在app.py中修改`MAX_CONTENT_LENGTH`

3. **AI API费用**
   - 使用AI分析会产生API调用费用
   - 建议先使用少量数据测试

4. **浏览器兼容性**
   - 推荐使用Chrome、Firefox、Edge等现代浏览器
   - IE浏览器不支持

## 常见问题

**Q: 为什么AI分析失败？**
A: 请检查：
- API密钥是否正确
- API地址是否可访问
- 是否有足够的API额度

**Q: Excel列名识别不正确怎么办？**
A: 系统会自动识别包含"星"、"rating"、"内容"、"content"、"翻译"、"translation"等关键词的列。建议使用这些关键词命名列。

**Q: 生成的Markdown文件在哪里？**
A: 在`output/`目录下，文件名格式为`reviews_YYYYMMDD_HHMMSS.md`

## 部署架构说明

### 本地运行 vs 云端部署

| 特性 | 本地运行 | Vercel | Railway/Render |
|------|---------|--------|----------------|
| 文件持久化 | ✅ | ❌ | ✅ |
| 运行时间限制 | 无限制 | 10秒 | 无限制 |
| 成本 | 免费 | 免费 | 免费额度 |
| HTTPS | 需配置 | 自动 | 自动 |
| 适用场景 | 开发测试 | 演示/轻量使用 | 生产环境 |

**Vercel部署说明**：
- 由于Serverless特性，上传的文件和生成的Markdown不会持久保存
- Markdown内容会在前端显示，用户可手动保存
- 适合演示和个人使用，如需持久化存储请使用Railway或本地部署

## 许可证

MIT License

## 联系方式

如有问题或建议，欢迎提Issue！

---

## 🌟 Star History

如果这个项目对你有帮助，请给个Star ⭐️
