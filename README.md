# 📚 引导式阅读系统 (Guided Reading System)

一个基于AI的智能阅读辅助系统，通过自动生成引导性问题、知识卡片和学习报告，帮助用户更高效地阅读和理解书籍内容。

## ✨ 核心功能

### 🎯 智能问题生成
- 自动生成三种类型的问题：
  - **事实性问题** - 检验对基本信息的理解
  - **理解性问题** - 深化对内容的理解
  - **思辨性问题** - 培养批判性思维
- 支持自定义问题难度（1-5级）
- AI生成答案解析

### 💡 知识卡片
- 自动提取章节关键概念
- 生成知识解释卡片
- 支持多种类型：定义、概念、示例等
- 点击关键词即可查看详细解释

### ✅ 成效检验
- 实时评估答案正确性
- 提供个性化反馈
- 分析薄弱环节
- 生成学习建议

### 📊 学习报告
- 整体学习进度统计
- 章节级详细分析
- 优势与改进建议
- 个性化学习推荐

### 📝 交互记录
- 支持高亮、笔记、书签等交互
- 记录学习轨迹
- 分析学习行为

## 🛠️ 技术栈

### 前端
- **Next.js 15** - React框架，使用App Router
- **TypeScript** - 类型安全的JavaScript
- **Tailwind CSS** - 实用优先的CSS框架
- **shadcn/ui** - 高质量的UI组件库
- **Lucide React** - 美观的图标库

### 后端
- **FastAPI** - 现代化的Python Web框架
- **SQLAlchemy** - Python SQL工具包和ORM
- **智谱AI** - AI能力提供方
  - 大语言模型（GLM-4）
  - 文档解析
  - 智能问答

### 数据库
- **SQLite** - 轻量级关系型数据库
- **Prisma** - 现代化的ORM工具

## 📁 项目结构

```
GuidedReadingSystem/
├── src/                          # Next.js前端代码
│   ├── app/                       # App Router页面
│   │   ├── api/                   # API路由
│   │   │   ├── books/             # 书籍相关API
│   │   │   ├── questions/          # 问题相关API
│   │   │   ├── knowledge/          # 知识卡片相关API
│   │   │   ├── assessment/        # 成效检验API
│   │   │   ├── interactions/      # 交互记录API
│   │   │   └── reports/          # 学习报告API
│   │   ├── read/[bookId]/       # 阅读页面
│   │   └── page.tsx             # 主页
│   ├── components/                # React组件
│   │   └── ui/                 # UI组件
│   └── lib/                     # 工具函数
├── mini-services/
│   └── pdf-backend/             # Python后端服务
│       ├── app/
│       │   ├── api/              # FastAPI路由
│       │   ├── models/           # 数据库模型
│       │   ├── schemas/          # Pydantic schemas
│       │   ├── services/         # 业务逻辑
│       │   │   ├── pdf_service.py
│       │   │   ├── question_service.py
│       │   │   ├── knowledge_service.py
│       │   │   ├── assessment_service.py
│       │   │   ├── interaction_service.py
│       │   │   └── report_service.py
│       │   └── main.py          # FastAPI应用入口
│       └── uploads/             # 上传的PDF文件
├── prisma/                     # Prisma配置
├── public/                     # 静态资源
└── README.md                   # 项目说明
```

## 🚀 快速开始

### 前置要求
- Node.js 18+
- Python 3.9+
- Bun (推荐) 或 npm

### 安装依赖

```bash
# 安装前端依赖
cd /path/to/GuidedReadingSystem
bun install

# 安装后端依赖
cd mini-services/pdf-backend
pip install -r requirements.txt
```

### 启动服务

```bash
# 启动后端服务 (终端1)
cd mini-services/pdf-backend
python3 -m uvicorn app.main:app --host 0.0.0.0 --port 3030 --reload

# 启动前端服务 (终端2)
cd /path/to/GuidedReadingSystem
bun run dev
```

### 访问应用

- 前端: http://localhost:3000
- 后端API文档: http://localhost:3030/docs

## 📖 使用指南

1. **上传书籍**
   - 点击主页的"上传PDF"按钮
   - 选择PDF文件并填写书名、作者信息
   - 系统自动解析PDF并提取章节

2. **阅读书籍**
   - 从书籍列表选择要阅读的书籍
   - 在左侧选择章节
   - 查看章节内容

3. **生成问题**
   - 切换到"引导问题"标签页
   - 点击"生成问题"按钮
   - 系统自动生成三种类型的问题

4. **回答问题**
   - 在问题下方输入答案
   - 点击"提交答案"
   - 查看AI生成的反馈和解析

5. **查看知识卡片**
   - 切换到"知识卡片"标签页
   - 点击"生成知识卡片"按钮
   - 查看关键概念的解释

6. **生成学习报告**
   - 切换到"学习报告"标签页
   - 点击"生成学习报告"按钮
   - 查看整体学习情况和个性化建议

## 🔧 配置说明

### 后端配置

编辑 `mini-services/pdf-backend/app/config.py`:

```python
# 智谱AI配置
ZHIPU_API_KEY = "your-api-key"  # 替换为你的API密钥
ZHIPU_API_URL = "https://open.bigmodel.cn/api/paas/v4/chat/completions"

# 数据库配置
DATABASE_URL = "sqlite:///./pdf_reader.db"
```

### 前端配置

前端会自动连接到 `http://localhost:3030` 的后端服务。

## 📝 开发说明

### 添加新功能

1. **后端**
   - 在 `app/models/models.py` 添加数据库模型
   - 在 `app/schemas/schemas.py` 添加Pydantic schemas
   - 在 `app/services/` 添加业务逻辑
   - 在 `app/api/` 添加API路由
   - 在 `app/main.py` 注册路由

2. **前端**
   - 在 `src/app/api/` 添加API代理路由
   - 在 `src/components/` 添加React组件
   - 在页面中使用组件和API

### 代码规范

- **Python**: 遵循PEP 8规范
- **TypeScript**: 使用严格模式
- **组件**: 使用函数式组件和Hooks
- **API**: RESTful风格

## 🤝 贡献

欢迎提交Issue和Pull Request！

## 📄 许可证

MIT License

---

Built with ❤️ for better reading experience 📚
EOF