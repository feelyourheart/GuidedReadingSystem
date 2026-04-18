# PDF Backend Service

基于FastAPI的PDF解析和引导式阅读系统后端服务。

## 功能特性

### 已实现

- ✅ **数据库模型** - 完整的数据模型（书籍、章节、问题、知识卡片等）
- ✅ **PDF上传** - 支持PDF文件上传
- ✅ **文本提取** - 使用pdfplumber提取PDF文本内容
- ✅ **章节识别** - 自动检测章节标题和章节边界
- ✅ **书籍管理** - CRUD操作
- ✅ **章节管理** - CRUD操作
- ✅ **API文档** - 自动生成的Swagger文档

### 待实现

- ⏳ **AI问题生成** - 使用LLM生成三种类型的问题
- ⏳ **知识卡片生成** - 智能生成知识点解释
- ⏳ **题目验证** - 答案评分和反馈
- ⏳ **用户进度跟踪** - 学习进度管理

## 技术栈

- **Web框架**: FastAPI 0.104.1
- **数据库**: SQLite + SQLAlchemy 2.0
- **PDF处理**: pdfplumber 0.10.3
- **数据验证**: Pydantic 2.5.0
- **ASGI服务器**: Uvicorn

## 目录结构

```
pdf-backend/
├── app/
│   ├── api/           # API路由
│   │   ├── books.py   # 书籍管理API
│   │   └── chapters.py # 章节管理API
│   ├── models/        # 数据库模型
│   │   └── models.py
│   ├── schemas/       # Pydantic schemas
│   │   └── schemas.py
│   ├── services/      # 业务逻辑
│   │   └── pdf_service.py
│   ├── __init__.py
│   ├── database.py    # 数据库配置
│   ├── db_utils.py    # 数据库工具
│   └── main.py        # FastAPI主应用
├── db/                # 数据库文件目录
├── uploads/           # PDF文件上传目录
├── requirements.txt    # Python依赖
└── package.json       # Bun运行脚本
```

## 快速开始

### 1. 安装依赖

```bash
cd mini-services/pdf-backend
pip install -r requirements.txt
```

### 2. 启动服务

#### 使用Bun（推荐）
```bash
bun run dev
```

#### 或直接使用Python
```bash
python -m uvicorn app.main:app --host 0.0.0.0 --port 3030 --reload
```

服务将在 `http://localhost:3030` 启动。

### 3. 访问API文档

启动服务后，访问以下URL查看自动生成的API文档：

- Swagger UI: http://localhost:3030/docs
- ReDoc: http://localhost:3030/redoc

## API接口

### 书籍管理

#### 上传书籍
```bash
POST /api/books/upload

Form Data:
- file: PDF文件
- title: 书籍标题（可选）
- author: 作者（可选）
```

#### 获取书籍列表
```bash
GET /api/books
```

#### 获取书籍详情
```bash
GET /api/books/{book_id}
```

#### 删除书籍
```bash
DELETE /api/books/{book_id}
```

### 章节管理

#### 获取章节列表
```bash
GET /api/chapters
Query Params:
- book_id: 书籍ID（可选）
```

#### 获取章节详情
```bash
GET /api/chapters/{chapter_id}
```

#### 更新章节
```bash
PUT /api/chapters/{chapter_id}
```

#### 获取指定书籍的章节
```bash
GET /api/chapters/book/{book_id}
```

## 数据库模型

### Book（书籍）
- id: 唯一标识
- title: 书名
- author: 作者
- file_name: 文件名
- file_path: 文件路径
- total_pages: 总页数

### Chapter（章节）
- id: 唯一标识
- book_id: 所属书籍ID
- title: 章节标题
- chapter_num: 章节序号
- start_page: 起始页
- end_page: 结束页
- content: 文本内容
- summary: AI生成的摘要（待实现）

### Question（问题）
- id: 唯一标识
- chapter_id: 所属章节ID
- type: 问题类型（factual/comprehension/critical）
- difficulty: 难度等级（1-5）
- question: 问题内容
- correct_answer: 正确答案
- explanation: 答案解析

### KnowledgeCard（知识卡片）
- id: 唯一标识
- chapter_id: 所属章节ID
- keyword: 关键词
- title: 标题
- content: 内容
- type: 类型（definition/concept/example/diagram）

### UserAnswer（用户答题记录）
- id: 唯一标识
- question_id: 问题ID
- user_id: 用户ID
- answer: 用户答案
- is_correct: 是否正确

### UserProgress（用户进度）
- id: 唯一标识
- user_id: 用户ID
- book_id: 书籍ID
- chapter_id: 章节ID
- current_page: 当前页码
- completed: 是否完成
- score: 分数

### UserConfig（用户配置）
- id: 唯一标识
- user_id: 用户ID
- knowledge_level: 知识水平（1-5）
- question_difficulty: 问题难度偏好（1-5）
- learning_goals: 学习目标

## PDF解析功能

### 自动章节识别

系统使用正则表达式匹配常见的章节标题模式：

- 第X章 / 第X节 / 第X篇
- Chapter X
- X. 标题（数字编号）
- PART X

支持的章节标题模式可以通过修改 `PDFParser.detect_chapters()` 方法中的正则表达式来扩展。

### 文本提取

使用 `pdfplumber` 库提取PDF文本内容，保留了原始的文本布局和格式。

## 开发计划

### Phase 1: 基础功能（当前）
- ✅ 数据库模型
- ✅ PDF上传和解析
- ✅ 章节识别
- ✅ 基础API接口

### Phase 2: AI能力
- ⏳ 集成LLM问题生成
- ⏳ 知识卡片生成
- ⏳ 答案验证
- ⏳ 个性化推荐

### Phase 3: 进度跟踪
- ⏳ 用户进度管理
- ⏳ 学习统计
- ⏳ 学习报告生成

### Phase 4: 优化
- ⏳ 性能优化
- ⏳ 错误处理
- ⏳ 安全加固

## 与前端集成

Python后端运行在 `3030` 端口，前端Next.js通过以下方式调用：

```typescript
// 使用XTransformPort参数调用Python后端
const response = await fetch('/api/books/upload?XTransformPort=3030', {
  method: 'POST',
  body: formData
});
```

## 故障排查

### 数据库锁定错误

如果遇到 `database is locked` 错误，确保：
1. 只有一个进程在写入数据库
2. 正确使用 `get_db()` 依赖注入
3. 数据库操作后正确调用 `db.commit()` 或 `db.rollback()`

### PDF解析失败

1. 检查PDF文件是否损坏
2. 确认是文本型PDF（非扫描图片）
3. 查看服务器日志获取详细错误信息

### 章节识别不准确

1. 修改 `PDFParser.detect_chapters()` 中的正则表达式模式
2. 考虑添加更多章节标题模式
3. 对于特殊格式的书籍，可能需要自定义规则

## 贡献指南

欢迎提交Issue和Pull Request！

## 许可证

MIT
