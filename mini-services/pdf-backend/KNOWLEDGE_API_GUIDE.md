# 知识卡片生成API使用指南

## 概述

知识卡片生成服务基于z-ai-web-dev-sdk，可以为PDF书籍章节自动生成知识卡片，帮助用户理解关键概念。

**核心功能**：
- **关键词提取**：自动从章节内容中提取核心概念
- **知识卡片生成**：为关键词生成详细的解释卡片
- **即时文本解释**：为用户选中的文本提供即时解释

## API接口

### 1. 生成知识卡片

**接口**：`POST /api/knowledge/generate`

**请求参数**：
```json
{
  "chapter_id": "chapter_xxx",
  "keywords": ["关键词1", "关键词2"],
  "user_level": 3,
  "card_type": "definition"
}
```

**参数说明**：
| 参数 | 类型 | 必填 | 默认值 | 说明 |
|------|------|------|--------|------|
| chapter_id | string | 是 | - | 章节ID |
| keywords | array | 否 | null | 关键词列表（不提供则自动提取） |
| user_level | integer | 否 | 3 | 用户知识水平（1-5） |
| card_type | string | 否 | "definition" | 卡片类型（definition/concept） |

**响应示例**：
```json
{
  "success": true,
  "chapter_id": "chapter_xxx",
  "cards_created": 2,
  "keywords_used": ["机器学习", "深度学习"],
  "message": "成功生成 2 个知识卡片",
  "cards": [
    {
      "id": "card_abc123",
      "chapter_id": "chapter_xxx",
      "keyword": "机器学习",
      "title": "机器学习",
      "content": "机器学习是一种使计算机能够从数据中学习的...",
      "type": "definition",
      "related_text": null
    }
  ]
}
```

### 2. 提取关键词

**接口**：`POST /api/knowledge/extract-keywords`

**请求参数**：
```json
{
  "chapter_id": "chapter_xxx",
  "count": 5
}
```

**响应示例**：
```json
{
  "success": true,
  "keywords": ["机器学习", "深度学习", "神经网络", "算法", "数据"]
}
```

### 3. 文本解释

**接口**：`POST /api/knowledge/explain`

**请求参数**：
```json
{
  "text": "机器学习",
  "chapter_id": "chapter_xxx",
  "user_level": 3
}
```

**响应示例**：
```json
{
  "success": true,
  "explanation": "机器学习是人工智能的一个分支...",
  "type": "术语",
  "simplified": "让计算机从数据中学习的技术"
}
```

### 4. 获取知识卡片列表

**接口**：`GET /api/knowledge`

**查询参数**：
- `chapter_id`（可选）：章节ID
- `card_type`（可选）：卡片类型

**示例**：
```
GET /api/knowledge?chapter_id=chapter_xxx&card_type=definition
```

### 5. 获取章节知识卡片

**接口**：`GET /api/knowledge/chapter/{chapter_id}`

**查询参数**：
- `card_type`（可选）：卡片类型

### 6. 获取卡片详情

**接口**：`GET /api/knowledge/{card_id}`

### 7. 删除卡片

**接口**：`DELETE /api/knowledge/{card_id}`

### 8. 删除章节所有卡片

**接口**：`DELETE /api/knowledge/chapter/{chapter_id}`

## 使用示例

### cURL示例

#### 生成知识卡片（自动提取关键词）
```bash
curl -X POST "http://localhost:3030/api/knowledge/generate" \
  -H "Content-Type: application/json" \
  -d '{
    "chapter_id": "chapter_xxx",
    "user_level": 3,
    "card_type": "definition"
  }'
```

#### 生成知识卡片（指定关键词）
```bash
curl -X POST "http://localhost:3030/api/knowledge/generate" \
  -H "Content-Type: application/json" \
  -d '{
    "chapter_id": "chapter_xxx",
    "keywords": ["机器学习", "深度学习"],
    "user_level": 3
  }'
```

#### 提取关键词
```bash
curl -X POST "http://localhost:3030/api/knowledge/extract-keywords" \
  -H "Content-Type: application/json" \
  -d '{
    "chapter_id": "chapter_xxx",
    "count": 5
  }'
```

#### 文本解释
```bash
curl -X POST "http://localhost:3030/api/knowledge/explain" \
  -H "Content-Type: application/json" \
  -d '{
    "text": "机器学习",
    "chapter_id": "chapter_xxx",
    "user_level": 3
  }'
```

### Python示例

```python
import requests

# 生成知识卡片
response = requests.post(
    "http://localhost:3030/api/knowledge/generate",
    json={
        "chapter_id": "chapter_xxx",
        "user_level": 3,
        "card_type": "definition"
    }
)

result = response.json()
print(f"生成了 {result['cards_created']} 个知识卡片")

for card in result['cards']:
    print(f"\n关键词: {card['keyword']}")
    print(f"标题: {card['title']}")
    print(f"内容: {card['content'][:100]}...")
```

### JavaScript/TypeScript示例

```typescript
// 生成知识卡片
const response = await fetch('/api/knowledge/generate?XTransformPort=3030', {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json',
  },
  body: JSON.stringify({
    chapter_id: 'chapter_xxx',
    user_level: 3,
    card_type: 'definition'
  })
});

const result = await response.json();
console.log(`生成了 ${result.cards_created} 个知识卡片`);

result.cards.forEach((card) => {
  console.log(`\n关键词: ${card.keyword}`);
  console.log(`标题: ${card.title}`);
  console.log(`内容: ${card.content.substring(0, 100)}...`);
});
```

## 用户知识水平说明

系统根据用户知识水平调整讲解风格：

| 等级 | 角色 | 讲解风格 |
|------|------|----------|
| 1 | 学习伙伴 | 用最简单直接的语言解释，避免专业术语，用生活中的例子 |
| 2 | 教师 | 用通俗易懂的语言解释，提供贴切的例子，帮助理解 |
| 3 | 教师 | 平衡专业性和可理解性 |
| 4 | 专家 | 使用专业但清晰的语言，深入浅出地解释，可以包含一些专业细节 |
| 5 | 专家 | 提供深入的专业解释 |

## 卡片类型说明

### definition（定义卡片）
- 主要提供概念的定义
- 包含简洁的1-2句话定义
- 详细的解释和例子
- 适合基础概念

### concept（概念卡片）
- 更深入地解释概念
- 包含概念的内涵和外延
- 与其他概念的关系
- 适合复杂概念

## 测试

### 运行测试脚本

```bash
cd /home/z/my-project/mini-services/pdf-backend
python test_knowledge.py
```

### 使用Swagger测试

1. 启动服务后，访问 http://localhost:3030/docs
2. 找到 `/api/knowledge/generate` 接口
3. 点击 "Try it out"
4. 填写参数并执行

## 注意事项

1. **内容长度限制**：为避免超时，生成时会将内容裁剪到2000字符
2. **关键词数量**：建议每个章节生成3-5个知识卡片
3. **生成时间**：每个卡片生成大约需要10-20秒
4. **错误处理**：如果生成失败，会返回错误信息，可以重试
5. **知识水平**：根据实际用户选择合适的知识水平

## 前端集成建议

### 1. 阅读界面集成
```typescript
// 用户点击关键词时
const handleKeywordClick = async (keyword: string) => {
  const response = await fetch('/api/knowledge/explain?XTransformPort=3030', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      text: keyword,
      chapter_id: currentChapterId,
      user_level: userLevel
    })
  });

  const result = await response.json();
  // 显示解释弹窗
  showExplanationPopup(result.explanation);
};
```

### 2. 章节开始时生成知识卡片
```typescript
// 进入新章节时
useEffect(() => {
  const generateCards = async () => {
    await fetch('/api/knowledge/generate?XTransformPort=3030', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        chapter_id: chapterId,
        user_level: userLevel
      })
    });
  };

  generateCards();
}, [chapterId]);
```

## 下一步

知识卡片生成服务已经完成，接下来可以：
1. 实现题目验证服务
2. 开发前端阅读界面，集成知识卡片功能
3. 实现用户进度跟踪
