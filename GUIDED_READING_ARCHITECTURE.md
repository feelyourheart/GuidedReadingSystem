# 引导式阅读系统 - 开发架构规划

## 项目概述

**项目名称**：引导式阅读（AI阅读教练）
**核心目标**：基于大模型的PDF书籍智能阅读助手，通过问题引导、知识辅助和成效检验，提升用户阅读效率和理解深度。

---

## 一、核心功能设计

### 1.1 产品核心引擎

#### 1.1.1 个性化问题生成（核心驱动力）
- **事实性问题**：考察对基本概念和关键信息的记忆
- **理解性问题**：考察对概念之间联系的把握
- **思辨性问题**：启发用户进行批判性思考和知识迁移
- **个性化调整**：根据用户知识水平和互动表现动态调整难度

#### 1.1.2 即时知识辅助（扫除阅读障碍）
- **划词/划句翻译与解释**：简洁易懂的定义
- **知识卡片**：重要概念的详细讲解（图表、示例等）
- **智能高亮**：高亮与引导性问题相关的关键段落

#### 1.1.3 多样化成效检验（成果验证）
- **关键词填空**：强化核心概念记忆
- **概念匹配**：区分相关概念
- **案例分析题**：考察举一反三能力
- **即时反馈与评分**：动态评估学习效果

---

## 二、技术架构

### 2.1 整体架构图

```
┌─────────────────────────────────────────────────────────────┐
│                         前端层 (Next.js 15)                   │
├─────────────────────────────────────────────────────────────┤
│  书籍列表页  │  阅读界面  │  学习报告页  │  设置页面       │
│  - 上传PDF   │  - PDF渲染 │  - 进度统计  │  - 个人偏好     │
│  - 书架管理  │  - 问题面板│  - 成绩分析  │  - 难度调整     │
│              │  - 知识卡片│  - 薄弱点   │                  │
└──────────────┴────────────┴─────────────┴──────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────┐
│                       API层 (Next.js API Routes)            │
├─────────────────────────────────────────────────────────────┤
│  /api/books          - 书籍CRUD                              │
│  /api/parse          - PDF解析                               │
│  /api/questions      - 问题生成                              │
│  /api/explain        - 内容解释                              │
│  /api/quiz           - 题目生成与验证                        │
│  /api/progress       - 学习进度                              │
│  /api/report         - 学习报告                              │
└─────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────┐
│                    服务层 (Bun.js + TypeScript)              │
├─────────────────────────────────────────────────────────────┤
│  PDF解析服务         │  AI问题生成服务  │  知识辅助服务      │
│  - 文本提取          │  - LLM调用       │  - 上下文分析      │
│  - 章节识别          │  - LangChain     │  - 知识卡片生成    │
│  - 结构解析          │  - 提示词工程    │  - 翻译与解释      │
│                      │                 │                   │
│  题目生成服务        │  答案验证服务    │  学习分析服务      │
│  - 填空题生成        │  - 智能评分      │  - 进度跟踪        │
│  - 选择题生成        │  - 错题分析      │  - 薄弱点识别      │
│  - 案例分析生成      │  - 个性化反馈    │  - 报告生成        │
└──────────────────────┴─────────────────┴────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────┐
│                      AI能力层 (z-ai-web-dev-sdk)             │
├─────────────────────────────────────────────────────────────┤
│  LLM大模型          │  LangChain框架   │  Prompt管理        │
│  - 文本生成         │  - Chain编排     │  - 模板管理        │
│  - 问答能力         │  - Memory管理    │  - 动态调整        │
│  - 理解分析         │  - Agent能力     │                    │
└────────────────────┴──────────────────┴────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────┐
│                    数据层 (Prisma + SQLite)                  │
├─────────────────────────────────────────────────────────────┤
│  Book               │  Chapter         │  Question          │
│  - PDF文件存储      │  - 章节内容      │  - 问题类型        │
│  - 元数据           │  - 段落划分      │  - 难度等级        │
│                      │                 │                    │
│  UserAnswer         │  UserProgress   │  KnowledgeCard     │
│  - 答案记录         │  - 阅读进度      │  - 知识点内容      │
│  - 正确率           │  - 成绩统计      │  - 关联章节        │
└────────────────────┴─────────────────┴────────────────────┘
```

### 2.2 技术栈

| 层级 | 技术选型 | 说明 |
|------|---------|------|
| **前端框架** | Next.js 15 + App Router | React服务端渲染，SEO友好 |
| **开发语言** | TypeScript 5 | 类型安全 |
| **UI组件库** | shadcn/ui + Tailwind CSS 4 | 现代化组件库 |
| **状态管理** | Zustand + TanStack Query | 客户端与服务端状态 |
| **后端框架** | Next.js API Routes | 统一的全栈框架 |
| **AI SDK** | z-ai-web-dev-sdk | LLM和VLM能力 |
| **AI编排** | LangChain (安装langchain包) | 提示词工程和Agent |
| **PDF处理** | pdfjs-dist | 前端PDF渲染 |
| **数据库ORM** | Prisma | 类型安全的数据库操作 |
| **数据库** | SQLite | 轻量级本地数据库 |
| **存储** | 本地文件系统 | PDF文件存储 |

---

## 三、数据库设计

### 3.1 核心数据模型

```prisma
// 书籍模型
model Book {
  id          String   @id @default(cuid())
  title       String
  author      String?
  fileName    String
  filePath    String
  totalPages  Int
  uploadedAt  DateTime @default(now())
  updatedAt   DateTime @updatedAt

  chapters    Chapter[]
  userProgress UserProgress[]
}

// 章节模型
model Chapter {
  id          String   @id @default(cuid())
  bookId      String
  book        Book     @relation(fields: [bookId], references: [id], onDelete: Cascade)
  title       String
  chapterNum  Int
  startPage   Int
  endPage     Int
  content     String   // 提取的文本内容
  summary     String?  // AI生成的章节摘要

  questions   Question[]
  knowledgeCards KnowledgeCard[]
  userProgress UserProgress[]

  @@index([bookId])
}

// 问题模型
model Question {
  id          String   @id @default(cuid())
  chapterId   String
  chapter     Chapter  @relation(fields: [chapterId], references: [id], onDelete: Cascade)

  type        String   // factual, comprehension, critical
  difficulty  Int      // 1-5
  question    String
  options     String?  // JSON格式，用于选择题
  correctAnswer String
  explanation String?  // AI生成的答案解析

  answers     UserAnswer[]

  @@index([chapterId])
}

// 知识卡片模型
model KnowledgeCard {
  id          String   @id @default(cuid())
  chapterId   String
  chapter     Chapter  @relation(fields: [chapterId], references: [id], onDelete: Cascade)

  keyword     String   // 触发关键词
  title       String
  content     String
  type        String   // definition, concept, example, diagram
  relatedText String?  // 关联的原文段落

  @@index([chapterId])
}

// 用户答题记录
model UserAnswer {
  id          String   @id @default(cuid())
  questionId  String
  question    Question @relation(fields: [questionId], references: [id], onDelete: Cascade)

  userId      String
  answer      String
  isCorrect   Boolean
  answeredAt  DateTime @default(now())

  @@index([questionId])
}

// 用户进度
model UserProgress {
  id          String   @id @default(cuid())
  userId      String
  bookId      String
  book        Book     @relation(fields: [bookId], references: [id], onDelete: Cascade)
  chapterId   String
  chapter     Chapter  @relation(fields: [chapterId], references: [id], onDelete: Cascade)

  currentPage Int      @default(0)
  completed   Boolean  @default(false)
  score       Float?   // 平均分
  startedAt   DateTime @default(now())
  completedAt DateTime?

  @@unique([userId, bookId, chapterId])
  @@index([bookId])
}

// 用户配置
model UserConfig {
  id          String   @id @default(cuid())
  userId      String   @unique
  knowledgeLevel Int   // 1-5, 用户知识水平
  questionDifficulty Int // 1-5, 问题难度偏好
  learningGoals String? // 学习目标
}
```

---

## 四、AI功能实现方案

### 4.1 LLM + LangChain集成

虽然使用z-ai-web-dev-sdk，但可以通过LangChain的模式来组织提示词和对话逻辑：

```typescript
// lib/ai/question-generator.ts
import ZAI from 'z-ai-web-dev-sdk';

// 使用LangChain风格的Chain设计
class QuestionGeneratorChain {
  async generateFactualQuestions(context: string, count: number = 3) {
    const prompt = `基于以下文本内容，生成${count}个事实性问题。
要求：
1. 问题需要基于文本中的具体信息
2. 答案应该明确且唯一
3. 难度适中

文本内容：
${context}

请以JSON格式返回，格式如下：
{
  "questions": [
    {
      "question": "问题文本",
      "correctAnswer": "正确答案",
      "explanation": "简要解析"
    }
  ]
}`;

    const zai = await ZAI.create();
    const completion = await zai.chat.completions.create({
      messages: [
        { role: 'assistant', content: '你是一个专业的教育工作者，擅长设计各种类型的问题。' },
        { role: 'user', content: prompt }
      ],
      thinking: { type: 'disabled' }
    });

    return JSON.parse(completion.choices[0].message.content);
  }

  async generateComprehensionQuestions(context: string, count: number = 2) {
    const prompt = `基于以下文本内容，生成${count}个理解性问题。
要求：
1. 考察对概念之间关系的理解
2. 需要一定推理和分析
3. 答案有明确的依据

文本内容：
${context}

JSON格式返回...`;

    // 实现类似上面
  }

  async generateCriticalQuestions(context: string, count: number = 2) {
    const prompt = `基于以下文本内容，生成${count}个思辨性问题。
要求：
1. 启发批判性思考
2. 鼓励知识迁移和应用
3. 没有标准答案，重视推理过程

文本内容：
${context}

JSON格式返回...`;

    // 实现类似上面
  }
}
```

### 4.2 问题生成提示词模板

```typescript
// lib/ai/prompts.ts
export const QUESTION_PROMPTS = {
  factual: (text: string, difficulty: number, count: number) => `
你是一位经验丰富的一线教师，擅长设计能够考察学生基础认知的问题。

【任务】
基于给定的文本，设计${count}个事实性问题。

【难度等级】${difficulty}/5

【要求】
1. 问题必须直接源于文本中的具体信息
2. 答案唯一明确，避免歧义
3. 问题要覆盖文本中的关键信息点
4. 适当考察重要细节

【文本】
${text}

【输出格式】
请严格按照以下JSON格式输出，不要包含其他文字：
{
  "questions": [
    {
      "question": "问题文本",
      "correctAnswer": "答案",
      "explanation": "答案解析（解释为什么是这个答案）",
      "relatedText": "文本中的相关片段"
    }
  ]
}
  `,

  comprehension: (text: string, difficulty: number, count: number) => `
你是一位深谙认知科学的教师，擅长设计考察学生深度理解的问题。

【任务】
基于给定的文本，设计${count}个理解性问题。

【难度等级】${difficulty}/5

【要求】
1. 考察对概念之间内在联系的把握
2. 需要一定的推理和分析能力
3. 答案需要基于文本逻辑推导
4. 避免简单的信息复制

【文本】
${text}

【输出格式】
请严格按照以下JSON格式输出，不要包含其他文字：
{
  "questions": [
    {
      "question": "问题文本",
      "correctAnswer": "答案",
      "explanation": "答案解析（说明推理过程）",
      "relatedText": "文本中的相关片段"
    }
  ]
}
  `,

  critical: (text: string, difficulty: number, count: number) => `
你是一位注重批判性思维培养的教育专家，擅长设计启发性的问题。

【任务】
基于给定的文本，设计${count}个思辨性问题。

【难度等级】${difficulty}/5

【要求】
1. 启发用户进行批判性思考
2. 鼓励知识的迁移和应用
3. 重视推理过程而非标准答案
4. 引导用户从不同角度思考

【文本】
${text}

【输出格式】
请严格按照以下JSON格式输出，不要包含其他文字：
{
  "questions": [
    {
      "question": "问题文本",
      "sampleAnswer": "参考答案（开放性，仅供方向引导）",
      "discussionPoints": "讨论要点（列出应该思考的几个方向）",
      "relatedText": "文本中的相关片段"
    }
  ]
}
  `
};
```

### 4.3 知识卡片生成

```typescript
// lib/ai/knowledge-card-generator.ts
export class KnowledgeCardGenerator {
  async generateExplanation(
    keyword: string,
    context: string,
    userLevel: number
  ) {
    const prompt = `你是${userLevel >= 4 ? '专家' : userLevel >= 2 ? '教师' : '学习伙伴'}级别的知识讲解者。

【关键词】${keyword}

【上下文】
${context}

【任务】
为该关键词生成一个清晰易懂的解释卡片。

【要求】
1. 用简单直接的语言解释概念
2. 提供一个贴切的例子
3. 如果适用，说明与其他概念的关系
4. 语言风格要符合用户知识水平${userLevel}/5

【输出格式】JSON：
{
  "title": "${keyword}",
  "definition": "简洁定义",
  "explanation": "详细解释（1-3段）",
  "example": "具体例子",
  "relatedConcepts": ["相关概念1", "相关概念2"]
}`;

    const zai = await ZAI.create();
    const completion = await zai.chat.completions.create({
      messages: [
        { role: 'user', content: prompt }
      ],
      thinking: { type: 'disabled' }
    });

    return JSON.parse(completion.choices[0].message.content);
  }
}
```

### 4.4 题目生成与验证

```typescript
// lib/ai/quiz-generator.ts
export class QuizGenerator {
  async generateFillBlanks(
    context: string,
    keywords: string[],
    difficulty: number
  ) {
    const prompt = `基于以下文本，设计${keywords.length}个填空题。

【关键词】${keywords.join(', ')}

【文本】
${context}

【要求】
1. 每个填空题考察一个关键词
2. 挖空的长度要适中
3. 提供明确的上下文提示
4. 难度等级${difficulty}/5

【输出格式】JSON：
{
  "questions": [
    {
      "question": "带空格的题目文本（用___表示空格）",
      "answers": ["正确答案1", "可接受的替代答案"],
      "hint": "提示信息"
    }
  ]
}`;

    // 实现调用
  }

  async generateCaseStudy(
    context: string,
    difficulty: number
  ) {
    const prompt = `基于以下文本内容，设计一个案例分析题。

【文本】
${context}

【要求】
1. 创建一个小型的应用场景
2. 问题要考察理解和应用能力
3. 提供评分标准
4. 难度等级${difficulty}/5

【输出格式】JSON：
{
  "case": "案例描述",
  "question": "问题文本",
  "rubric": {
    "理解": "评分标准-理解维度",
    "应用": "评分标准-应用维度",
    "分析": "评分标准-分析维度"
  }
}`;

    // 实现调用
  }

  async validateAnswer(
    question: Question,
    userAnswer: string
  ): Promise<{ isCorrect: boolean; feedback: string; score: number }> {
    if (question.type === 'critical') {
      // 开放性问题，需要AI辅助评分
      const prompt = `以下是一个开放性问题，请对用户答案进行评分。

【问题】${question.question}

【参考答案】${question.correctAnswer}

【用户答案】${userAnswer}

【任务】
1. 评估答案的质量（0-100分）
2. 给出具体的反馈和建议
3. 指出答案的优点和不足

【输出格式】JSON：
{
  "score": 数字,
  "feedback": "具体反馈",
  "strengths": ["优点1", "优点2"],
  "improvements": ["改进建议1", "改进建议2"]
}`;

      // 调用LLM获取评分
    } else {
      // 客观题，直接比对
      const isCorrect = userAnswer.trim().toLowerCase() ===
                       question.correctAnswer.trim().toLowerCase();
      return {
        isCorrect,
        feedback: isCorrect ? '回答正确！' : question.explanation || '回答错误',
        score: isCorrect ? 100 : 0
      };
    }
  }
}
```

### 4.5 个性化调整策略

```typescript
// lib/ai/personalization.ts
export class PersonalizationEngine {
  adjustDifficulty(
    userCorrectRate: number,
    currentDifficulty: number,
    questionType: string
  ): number {
    // 根据用户正确率动态调整难度
    if (userCorrectRate > 0.8 && currentDifficulty < 5) {
      return currentDifficulty + 1;
    } else if (userCorrectRate < 0.5 && currentDifficulty > 1) {
      return currentDifficulty - 1;
    }
    return currentDifficulty;
  }

  adaptPromptStyle(
    userLevel: number,
    questionType: string
  ): string {
    const styles = {
      low: '你是一位耐心的学习伙伴，用简单易懂的语言解释。',
      medium: '你是一位经验丰富的教师，善于启发和引导。',
      high: '你是一位领域专家，注重深度分析和批判性思考。'
    };

    if (userLevel <= 2) return styles.low;
    if (userLevel <= 4) return styles.medium;
    return styles.high;
  }
}
```

---

## 五、API设计

### 5.1 书籍管理API

```typescript
// POST /api/books - 上传书籍
interface UploadBookRequest {
  file: File;
}

// GET /api/books - 获取书籍列表
interface GetBooksResponse {
  books: Book[];
}

// GET /api/books/[id] - 获取书籍详情
interface GetBookResponse {
  book: Book;
  chapters: Chapter[];
}

// DELETE /api/books/[id] - 删除书籍
```

### 5.2 PDF解析API

```typescript
// POST /api/parse - 解析PDF
interface ParsePDFRequest {
  bookId: string;
  options?: {
    extractText: boolean;
    detectChapters: boolean;
    generateSummary: boolean;
  };
}

interface ParsePDFResponse {
  success: boolean;
  chapters: Chapter[];
  summary?: string;
}
```

### 5.3 问题生成API

```typescript
// POST /api/questions - 生成问题
interface GenerateQuestionsRequest {
  chapterId: string;
  types: ('factual' | 'comprehension' | 'critical')[];
  countPerType: number;
  difficulty: number;
}

interface GenerateQuestionsResponse {
  questions: Question[];
}
```

### 5.4 知识辅助API

```typescript
// POST /api/explain - 获取解释
interface GetExplanationRequest {
  keyword: string;
  chapterId: string;
  context: string;
}

interface GetExplanationResponse {
  explanation: {
    title: string;
    definition: string;
    explanation: string;
    example: string;
  };
}
```

### 5.5 题目与测验API

```typescript
// POST /api/quiz/generate - 生成测验
interface GenerateQuizRequest {
  chapterId: string;
  types: ('fillBlank' | 'choice' | 'caseStudy')[];
  difficulty: number;
}

// POST /api/quiz/submit - 提交答案
interface SubmitAnswerRequest {
  questionId: string;
  answer: string;
}

interface SubmitAnswerResponse {
  isCorrect: boolean;
  score: number;
  feedback: string;
}
```

### 5.6 进度与报告API

```typescript
// GET /api/progress/[userId] - 获取学习进度
interface GetProgressResponse {
  progress: UserProgress[];
  statistics: {
    totalBooks: number;
    completedBooks: number;
    totalQuestions: number;
    averageScore: number;
    weakPoints: string[];
  };
}

// GET /api/report/[userId] - 生成学习报告
interface GetReportResponse {
  report: {
    overview: string; // AI生成的总体评价
    strengths: string[];
    improvements: string[];
    recommendations: string[];
  };
}
```

---

## 六、前端页面设计

### 6.1 页面结构

```
/
├── books/              # 书籍管理
│   ├── list           # 书架列表
│   └── upload         # 上传页面
├── read/
│   ├── [bookId]/      # 阅读界面
│   │   └── [chapterId]/
├── report/            # 学习报告
└── settings/          # 个人设置
```

### 6.2 核心页面功能

#### 6.2.1 书架列表页 (`/books/list`)
- 展示所有上传的书籍
- 显示阅读进度
- 支持删除书籍
- 快速跳转到上次阅读位置

#### 6.2.2 阅读界面 (`/read/[bookId]/[chapterId]`)
- **主区域**：PDF渲染（使用pdfjs-dist）
- **左侧边栏**：
  - 章节导航
  - 引导性问题列表（可展开/收起）
- **右侧边栏**：
  - 知识卡片（点击关键词弹出）
  - 学习笔记
- **底部栏**：
  - 页码导航
  - 进度显示
  - 完成检验入口

#### 6.2.3 章节完成检验
- 填空题、选择题、案例分析
- 实时反馈
- 得分统计

#### 6.2.4 学习报告页 (`/report`)
- 阅读进度可视化
- 正确率趋势
- 薄弱知识点分析
- AI生成的个性化建议

---

## 七、开发阶段划分

### Phase 1：基础架构与数据层（Task 1-a, 1-b）
- 设计并实现数据库模型
- 实现PDF文件上传和存储
- 实现PDF文本提取和章节识别

### Phase 2：AI能力实现（Task 2-a, 2-b, 3）
- 实现问题生成服务（三种类型）
- 实现知识卡片生成服务
- 实现题目生成和答案验证服务
- 集成个性化调整逻辑

### Phase 3：前端界面开发（Task 4, 5）
- 书架和上传页面
- PDF阅读界面
- 问题展示和交互
- 知识卡片展示

### Phase 4：完善与优化（Task 6, 7）
- 学习报告页面
- 性能优化
- 用户体验优化
- 错误处理和边界情况

---

## 八、关键技术点

### 8.1 LangChain风格的实现
虽然使用z-ai-web-dev-sdk，但可以借鉴LangChain的设计模式：
- **Chain**：将多个LLM调用串联起来
- **Memory**：管理对话历史和上下文
- **Agent**：基于工具的智能决策

### 8.2 PDF处理
- **前端渲染**：pdfjs-dist
- **后端解析**：可以集成Python的pdfplumber（如果需要更强大的解析能力）

### 8.3 性能优化
- 问题生成结果缓存
- 分批处理大文件
- 流式响应处理长文本

### 8.4 用户体验
- 加载状态和骨架屏
- 错误提示和重试机制
- 离线阅读支持（可选）

---

## 九、依赖包清单

需要安装的额外包：
```json
{
  "dependencies": {
    "pdfjs-dist": "^4.0.0",
    "langchain": "^0.1.0"  // 如果需要LangChain的辅助功能
  }
}
```

---

## 十、下一步行动

1. ✅ 完成整体架构设计
2. ⏭️ 设计并实现数据库模型
3. ⏭️ 实现PDF解析服务
4. ⏭️ 实现AI问题生成服务
5. ⏭️ 开发前端阅读界面

---

**文档版本**: v1.0
**创建日期**: 2025
**最后更新**: 2025
