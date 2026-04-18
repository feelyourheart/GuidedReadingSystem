# 问题生成API使用指南

## 概述

问题生成服务基于z-ai-web-dev-sdk，可以为PDF书籍章节自动生成三种类型的问题：
- **事实性问题（factual）**：考察基本概念和关键信息的记忆
- **理解性问题（comprehension）**：考察概念之间联系的把握
- **思辨性问题（critical）**：启发批判性思考和知识迁移

## API接口

### 1. 生成问题

**接口**：`POST /api/questions/generate`

**请求参数**：
```json
{
  "chapter_id": "chapter_xxx",
  "types": ["factual", "comprehension", "critical"],
  "count_per_type": 2,
  "difficulty": 3
}
```

**参数说明**：
| 参数 | 类型 | 必填 | 默认值 | 说明 |
|------|------|------|--------|------|
| chapter_id | string | 是 | - | 章节ID |
| types | array | 否 | ["factual", "comprehension", "critical"] | 问题类型列表 |
| count_per_type | integer | 否 | 2 | 每种类型的问题数量（1-5） |
| difficulty | integer | 否 | 3 | 问题难度等级（1-5） |

**响应示例**：
```json
{
  "success": true,
  "chapter_id": "chapter_xxx",
  "questions_created": 6,
  "message": "成功生成 6 个问题",
  "questions": [
    {
      "id": "question_abc123",
      "chapter_id": "chapter_xxx",
      "type": "factual",
      "difficulty": 3,
      "question": "什么是机器学习？",
      "correct_answer": "机器学习是一种使计算机能够从数据中学习的方法...",
      "explanation": "机器学习的核心是通过算法从数据中学习模式...",
      "options": null
    }
  ]
}
```

### 2. 获取问题列表

**接口**：`GET /api/questions`

**查询参数**：
- `chapter_id`（可选）：章节ID
- `question_type`（可选）：问题类型（factual/comprehension/critical）

**示例**：
```
GET /api/questions?chapter_id=chapter_xxx&question_type=factual
```

### 3. 获取章节问题

**接口**：`GET /api/questions/chapter/{chapter_id}`

**查询参数**：
- `question_type`（可选）：问题类型

**示例**：
```
GET /api/questions/chapter/chapter_xxx?question_type=comprehension
```

### 4. 获取问题详情

**接口**：`GET /api/questions/{question_id}`

### 5. 删除问题

**接口**：`DELETE /api/questions/{question_id}`

### 6. 删除章节所有问题

**接口**：`DELETE /api/questions/chapter/{chapter_id}`

## 使用示例

### cURL示例

#### 生成问题
```bash
curl -X POST "http://localhost:3030/api/questions/generate" \
  -H "Content-Type: application/json" \
  -d '{
    "chapter_id": "chapter_xxx",
    "types": ["factual", "comprehension", "critical"],
    "count_per_type": 2,
    "difficulty": 3
  }'
```

#### 获取问题列表
```bash
curl "http://localhost:3030/api/questions?chapter_id=chapter_xxx"
```

#### 获取问题详情
```bash
curl "http://localhost:3030/api/questions/question_abc123"
```

### Python示例

```python
import requests

# 生成问题
response = requests.post(
    "http://localhost:3030/api/questions/generate",
    json={
        "chapter_id": "chapter_xxx",
        "types": ["factual", "comprehension", "critical"],
        "count_per_type": 2,
        "difficulty": 3
    }
)

result = response.json()
print(f"生成了 {result['questions_created']} 个问题")

for question in result['questions']:
    print(f"\n类型: {question['type']}")
    print(f"问题: {question['question']}")
    print(f"答案: {question['correct_answer']}")
```

### JavaScript/TypeScript示例

```typescript
// 生成问题
const response = await fetch('/api/questions/generate?XTransformPort=3030', {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json',
  },
  body: JSON.stringify({
    chapter_id: 'chapter_xxx',
    types: ['factual', 'comprehension', 'critical'],
    count_per_type: 2,
    difficulty: 3
  })
});

const result = await response.json();
console.log(`生成了 ${result.questions_created} 个问题`);

result.questions.forEach((q) => {
  console.log(`\n类型: ${q.type}`);
  console.log(`问题: ${q.question}`);
  console.log(`答案: ${q.correct_answer}`);
});
```

## 问题类型说明

### 1. 事实性问题（factual）
- **目的**：考察对基本概念和关键信息的记忆
- **特点**：
  - 答案唯一明确
  - 基于文本中的具体信息
  - 覆盖关键信息点
- **示例**：
  - "什么是机器学习？"
  - "深度学习的三个层次是什么？"

### 2. 理解性问题（comprehension）
- **目的**：考察对概念之间联系的把握
- **特点**：
  - 需要推理和分析
  - 答案基于文本逻辑推导
  - 避免简单信息复制
- **示例**：
  - "为什么深度学习在图像识别中表现更好？"
  - "监督学习和无监督学习的主要区别是什么？"

### 3. 思辨性问题（critical）
- **目的**：启发批判性思考和知识迁移
- **特点**：
  - 重视推理过程而非标准答案
  - 鼓励知识迁移和应用
  - 引导多角度思考
- **示例**：
  - "如果你要在医疗领域应用机器学习，会遇到哪些挑战？"
  - "深度学习的快速发展对社会有什么影响？"

## 难度等级说明

| 等级 | 说明 |
|------|------|
| 1 | 非常简单，直接从文本中找到答案 |
| 2 | 简单，需要基本的理解 |
| 3 | 中等，需要一定的推理 |
| 4 | 较难，需要深入分析 |
| 5 | 困难，需要综合运用知识 |

## 测试

### 运行测试脚本

```bash
cd /home/z/my-project/mini-services/pdf-backend
python test_questions.py
```

### 使用Swagger测试

1. 启动服务后，访问 http://localhost:3030/docs
2. 找到 `/api/questions/generate` 接口
3. 点击 "Try it out"
4. 填写参数并执行

## 注意事项

1. **内容长度限制**：为避免超时和token超限，问题生成时会将内容裁剪到3000字符
2. **生成时间**：每次生成可能需要10-30秒，请耐心等待
3. **错误处理**：如果生成失败，会返回错误信息，可以重试
4. **问题质量**：问题质量取决于原文内容的质量和清晰度
5. **思辨性问题**：思辨性问题启用了链式思考（thinking），生成时间可能更长

## 故障排查

### 问题生成失败
- 检查z-ai CLI是否正确安装和配置
- 查看服务器日志获取详细错误信息
- 确认章节内容不为空

### JSON解析失败
- 这可能是AI返回的格式不标准
- 代码会尝试提取JSON部分，但可能失败
- 可以查看日志中的原始响应内容

### 生成时间过长
- 减少count_per_type参数
- 减少types数量
- 检查网络连接

## 下一步

问题生成服务已经完成，接下来可以：
1. 实现知识卡片生成服务
2. 实现题目验证服务
3. 开发前端阅读界面，展示问题
