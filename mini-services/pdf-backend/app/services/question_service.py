"""
问题生成服务
基于z-ai-web-dev-sdk生成三种类型的问题
"""
import json
import re
import uuid
from typing import List, Dict, Optional, Literal
from sqlalchemy.orm import Session
from app.models.models import Chapter, Question
from app.services.zhipu_wrapper import get_zhipu_client, LLMResponse
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class QuestionGenerator:
    """问题生成器"""

    def __init__(self, zhipu_client=None):
        """
        初始化问题生成器

        Args:
            zhipu_client: 智谱AI客户端（可选）
        """
        self.zai = zhipu_client or get_zhipu_client()

    async def generate_factual_questions(
        self,
        context: str,
        difficulty: int = 3,
        count: int = 3
    ) -> List[Dict]:
        """
        生成事实性问题

        Args:
            context: 章节内容
            difficulty: 难度等级（1-5）
            count: 问题数量

        Returns:
            问题列表
        """
        prompt = f"""你是一位经验丰富的一线教师，擅长设计能够考察学生基础认知的问题。

【任务】
基于给定的文本，设计{count}个事实性问题。

【难度等级】{difficulty}/5

【要求】
1. 问题必须直接源于文本中的具体信息
2. 答案唯一明确，避免歧义
3. 问题要覆盖文本中的关键信息点
4. 适当考察重要细节

【文本】
{context}

【输出格式】
请严格按照以下JSON格式输出，不要包含其他文字：
{{
  "questions": [
    {{
      "question": "问题文本",
      "correctAnswer": "答案",
      "explanation": "答案解析（解释为什么是这个答案）",
      "relatedText": "文本中的相关片段"
    }}
  ]
}}"""

        system_prompt = "你是一个专业的教育工作者，擅长设计各种类型的问题。"

        response = await self.zai.chat_completion(
            prompt=prompt,
            system_prompt=system_prompt,
            thinking=False
        )

        if not response.success:
            logger.error(f"Failed to generate factual questions: {response.error}")
            return []

        return self._parse_questions(response.content, "factual")

    async def generate_comprehension_questions(
        self,
        context: str,
        difficulty: int = 3,
        count: int = 2
    ) -> List[Dict]:
        """
        生成理解性问题

        Args:
            context: 章节内容
            difficulty: 难度等级（1-5）
            count: 问题数量

        Returns:
            问题列表
        """
        prompt = f"""你是一位深谙认知科学的教师，擅长设计考察学生深度理解的问题。

【任务】
基于给定的文本，设计{count}个理解性问题。

【难度等级】{difficulty}/5

【要求】
1. 考察对概念之间内在联系的把握
2. 需要一定的推理和分析能力
3. 答案需要基于文本逻辑推导
4. 避免简单的信息复制

【文本】
{context}

【输出格式】
请严格按照以下JSON格式输出，不要包含其他文字：
{{
  "questions": [
    {{
      "question": "问题文本",
      "correctAnswer": "答案",
      "explanation": "答案解析（说明推理过程）",
      "relatedText": "文本中的相关片段"
    }}
  ]
}}"""

        system_prompt = "你是一个专业的教育工作者，擅长设计各种类型的问题。"

        response = await self.zai.chat_completion(
            prompt=prompt,
            system_prompt=system_prompt,
            thinking=False
        )

        if not response.success:
            logger.error(f"Failed to generate comprehension questions: {response.error}")
            return []

        return self._parse_questions(response.content, "comprehension")

    async def generate_critical_questions(
        self,
        context: str,
        difficulty: int = 3,
        count: int = 2
    ) -> List[Dict]:
        """
        生成思辨性问题

        Args:
            context: 章节内容
            difficulty: 难度等级（1-5）
            count: 问题数量

        Returns:
            问题列表
        """
        prompt = f"""你是一位注重批判性思维培养的教育专家，擅长设计启发性的问题。

【任务】
基于给定的文本，设计{count}个思辨性问题。

【难度等级】{difficulty}/5

【要求】
1. 启发用户进行批判性思考
2. 鼓励知识的迁移和应用
3. 重视推理过程而非标准答案
4. 引导用户从不同角度思考

【文本】
{context}

【输出格式】
请严格按照以下JSON格式输出，不要包含其他文字：
{{
  "questions": [
    {{
      "question": "问题文本",
      "correctAnswer": "参考答案（开放性，仅供方向引导）",
      "explanation": "讨论要点（列出应该思考的几个方向）",
      "relatedText": "文本中的相关片段"
    }}
  ]
}}"""

        system_prompt = "你是一个专业的教育工作者，擅长设计各种类型的问题。"

        response = await self.zai.chat_completion(
            prompt=prompt,
            system_prompt=system_prompt,
            thinking=True  # 思辨性问题启用链式思考
        )

        if not response.success:
            logger.error(f"Failed to generate critical questions: {response.error}")
            return []

        return self._parse_questions(response.content, "critical")

    def _parse_questions(self, content: str, question_type: str) -> List[Dict]:
        """
        解析AI返回的问题JSON

        Args:
            content: AI返回的内容
            question_type: 问题类型

        Returns:
            解析后的问题列表
        """
        try:
            # 添加日志：记录原始内容
            logger.info(f"AI返回的原始内容: {content[:500]}...")  # 只记录前500个字符

            # 尝试提取JSON部分
            json_match = re.search(r'\{[\s\S]*\}', content)
            if json_match:
                content = json_match.group(0)
                logger.info(f"提取的JSON: {content[:500]}...")  # 记录提取的JSON

            data = json.loads(content)

            if "questions" not in data:
                logger.warning(f"No 'questions' key in response. Available keys: {list(data.keys())}")
                logger.warning(f"Full response: {json.dumps(data, ensure_ascii=False, indent=2)[:1000]}...")
                return []

            questions = []
            for q in data["questions"]:
                questions.append({
                    "type": question_type,
                    "question": q.get("question", ""),
                    "correct_answer": q.get("correctAnswer", q.get("correct_answer", "")),
                    "explanation": q.get("explanation", ""),
                    "related_text": q.get("relatedText", q.get("related_text", ""))
                })

            return questions

        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse questions JSON: {str(e)}")
            logger.error(f"Content: {content[:1000]}...")
            return []
        except Exception as e:
            logger.error(f"Error parsing questions: {str(e)}")
            return []


class QuestionService:
    """问题服务"""

    def __init__(self):
        """初始化问题服务"""
        self.generator = QuestionGenerator()

    async def generate_questions_for_chapter(
        self,
        chapter_id: str,
        db: Session,
        types: List[Literal["factual", "comprehension", "critical"]] = None,
        count_per_type: int = 2,
        difficulty: int = 3
    ) -> Dict:
        """
        为章节生成问题

        Args:
            chapter_id: 章节ID
            db: 数据库会话
            types: 问题类型列表
            count_per_type: 每种类型的问题数量
            difficulty: 难度等级（1-5）

        Returns:
            生成结果
        """
        if types is None:
            types = ["factual", "comprehension", "critical"]

        # 获取章节
        chapter = db.query(Chapter).filter(Chapter.id == chapter_id).first()
        if not chapter:
            return {
                "success": False,
                "error": "Chapter not found"
            }

        # 裁剪过长的内容（限制在3000字符以内）
        context = chapter.content[:3000]
        if len(chapter.content) > 3000:
            context += "\n...(内容已截断)"

        all_questions = []

        # 生成各类型问题
        for question_type in types:
            logger.info(f"Generating {question_type} questions for chapter {chapter_id}")

            if question_type == "factual":
                questions = await self.generator.generate_factual_questions(
                    context=context,
                    difficulty=difficulty,
                    count=count_per_type
                )
            elif question_type == "comprehension":
                questions = await self.generator.generate_comprehension_questions(
                    context=context,
                    difficulty=difficulty,
                    count=count_per_type
                )
            elif question_type == "critical":
                questions = await self.generator.generate_critical_questions(
                    context=context,
                    difficulty=difficulty,
                    count=count_per_type
                )
            else:
                continue

            # 保存到数据库
            for q in questions:
                question = Question(
                    id=f"question_{uuid.uuid4().hex[:12]}",
                    chapter_id=chapter_id,
                    type=q["type"],
                    difficulty=difficulty,
                    question=q["question"],
                    correct_answer=q["correct_answer"],
                    explanation=q["explanation"]
                )
                db.add(question)
                all_questions.append(question)

        db.commit()

        # 刷新以获取生成的ID
        for question in all_questions:
            db.refresh(question)

        return {
            "success": True,
            "chapter_id": chapter_id,
            "questions_created": len(all_questions),
            "questions": all_questions
        }

    def get_questions_by_chapter(
        self,
        chapter_id: str,
        db: Session,
        question_type: Optional[str] = None
    ) -> List[Question]:
        """
        获取章节的问题列表

        Args:
            chapter_id: 章节ID
            db: 数据库会话
            question_type: 问题类型（可选）

        Returns:
            问题列表
        """
        query = db.query(Question).filter(Question.chapter_id == chapter_id)

        if question_type:
            query = query.filter(Question.type == question_type)

        return query.order_by(Question.difficulty, Question.id).all()

    def get_question(self, question_id: str, db: Session) -> Optional[Question]:
        """
        获取问题详情

        Args:
            question_id: 问题ID
            db: 数据库会话

        Returns:
            问题对象
        """
        return db.query(Question).filter(Question.id == question_id).first()
