"""
成效检验服务
"""
import logging
from typing import List, Dict, Optional
from sqlalchemy.orm import Session
from app.models.models import Question, UserAnswer, UserProgress, Chapter, Book
from app.schemas.schemas import (
    SubmitAnswerRequest,
    SubmitAnswerResponse,
    ChapterAssessmentResponse,
    BookAssessmentResponse
)
from app.services.zhipu_wrapper import get_zhipu_client, LLMResponse

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class AssessmentService:
    """成效检验服务"""

    def __init__(self):
        """初始化成效检验服务"""
        self.zhipu_client = get_zhipu_client()

    async def submit_answer(
        self,
        request: SubmitAnswerRequest,
        db: Session
    ) -> SubmitAnswerResponse:
        """
        提交答案并进行评估

        Args:
            request: 提交答案请求
            db: 数据库会话

        Returns:
            提交答案响应
        """
        # 获取问题
        question = db.query(Question).filter(
            Question.id == request.question_id
        ).first()

        if not question:
            raise ValueError("Question not found")

        # 判断答案是否正确
        is_correct = self._evaluate_answer(
            user_answer=request.answer,
            correct_answer=question.correct_answer,
            question_type=question.type
        )

        # 计算得分
        score = 1.0 if is_correct else 0.0

        # 保存答案记录
        user_answer = UserAnswer(
            id=f"answer_{hash(request.user_id + request.question_id)}",
            question_id=request.question_id,
            user_id=request.user_id,
            answer=request.answer,
            is_correct=is_correct
        )
        db.add(user_answer)

        # 更新用户进度
        progress = db.query(UserProgress).filter(
            UserProgress.user_id == request.user_id,
            UserProgress.chapter_id == question.chapter_id
        ).first()

        if progress:
            # 计算新的平均分
            all_answers = db.query(UserAnswer).join(Question).filter(
                Question.chapter_id == question.chapter_id,
                UserAnswer.user_id == request.user_id
            ).all()

            if all_answers:
                correct_count = sum(1 for a in all_answers if a.is_correct)
                progress.score = correct_count / len(all_answers)

        db.commit()

        # 生成反馈
        feedback = await self._generate_feedback(
            question=question,
            user_answer=request.answer,
            is_correct=is_correct
        )

        return SubmitAnswerResponse(
            success=True,
            is_correct=is_correct,
            correct_answer=question.correct_answer,
            explanation=question.explanation,
            feedback=feedback,
            score=score
        )

    def _evaluate_answer(
        self,
        user_answer: str,
        correct_answer: str,
        question_type: str
    ) -> bool:
        """
        评估答案是否正确

        Args:
            user_answer: 用户答案
            correct_answer: 正确答案
            question_type: 问题类型

        Returns:
            是否正确
        """
        # 标准化答案
        user_answer = user_answer.strip().lower()
        correct_answer = correct_answer.strip().lower()

        # 对于事实性问题，进行精确匹配
        if question_type == "factual":
            return user_answer == correct_answer

        # 对于理解性和思辨性问题，使用更宽松的匹配
        # 简单实现：检查用户答案是否包含关键词
        keywords = correct_answer.split()
        keyword_matches = sum(1 for kw in keywords if kw in user_answer)
        match_ratio = keyword_matches / len(keywords) if keywords else 0

        # 如果匹配度超过50%，认为正确
        return match_ratio >= 0.5

    async def _generate_feedback(
        self,
        question: Question,
        user_answer: str,
        is_correct: bool
    ) -> str:
        """
        生成个性化反馈

        Args:
            question: 问题对象
            user_answer: 用户答案
            is_correct: 是否正确

        Returns:
            反馈内容
        """
        if is_correct:
            return "回答正确！继续保持！"

        # 使用AI生成个性化反馈
        prompt = f"""请为以下错误答案提供简短的鼓励性反馈（不超过50字）：

问题：{question.question}
正确答案：{question.correct_answer}
用户答案：{user_answer}

请以鼓励的语气，指出用户的不足，并给出改进建议。"""

        try:
            response = await self.zhipu_client.chat_completion(
                prompt=prompt,
                system_prompt="你是一个友善的学习助手，擅长鼓励学生并提供建设性反馈。"
            )

            if response.success and response.content:
                return response.content.strip()
        except Exception as e:
            logger.error(f"Failed to generate feedback: {str(e)}")

        return "再想想，你可以的！"

    def get_chapter_assessment(
        self,
        chapter_id: str,
        user_id: str,
        db: Session
    ) -> ChapterAssessmentResponse:
        """
        获取章节成效检验结果

        Args:
            chapter_id: 章节ID
            user_id: 用户ID
            db: 数据库会话

        Returns:
            章节成效检验响应
        """
        # 获取章节的所有问题
        all_questions = db.query(Question).filter(
            Question.chapter_id == chapter_id
        ).all()

        # 获取用户的所有答案
        user_answers = db.query(UserAnswer).join(Question).filter(
            Question.chapter_id == chapter_id,
            UserAnswer.user_id == user_id
        ).all()

        total_questions = len(all_questions)
        answered_questions = len(user_answers)
        correct_count = sum(1 for a in user_answers if a.is_correct)
        average_score = correct_count / answered_questions if answered_questions > 0 else 0.0

        # 按问题类型统计
        type_breakdown = {}
        for q in all_questions:
            if q.type not in type_breakdown:
                type_breakdown[q.type] = {
                    "total": 0,
                    "answered": 0,
                    "correct": 0
                }
            type_breakdown[q.type]["total"] += 1

        for a in user_answers:
            q_type = a.question.type
            type_breakdown[q_type]["answered"] += 1
            if a.is_correct:
                type_breakdown[q_type]["correct"] += 1

        # 计算各类型得分
        for q_type in type_breakdown:
            breakdown = type_breakdown[q_type]
            breakdown["score"] = (
                breakdown["correct"] / breakdown["answered"]
                if breakdown["answered"] > 0 else 0.0
            )

        # 识别薄弱点
        weak_points = []
        for q_type, breakdown in type_breakdown.items():
            if breakdown["score"] < 0.6 and breakdown["answered"] > 0:
                type_names = {
                    "factual": "事实性问题",
                    "comprehension": "理解性问题",
                    "critical": "思辨性问题"
                }
                weak_points.append(type_names.get(q_type, q_type))

        # 生成学习建议
        suggestions = self._generate_suggestions(
            average_score=average_score,
            weak_points=weak_points,
            type_breakdown=type_breakdown
        )

        return ChapterAssessmentResponse(
            chapter_id=chapter_id,
            total_questions=total_questions,
            answered_questions=answered_questions,
            correct_count=correct_count,
            average_score=average_score,
            type_breakdown=type_breakdown,
            weak_points=weak_points,
            suggestions=suggestions
        )

    def get_book_assessment(
        self,
        book_id: str,
        user_id: str,
        db: Session
    ) -> BookAssessmentResponse:
        """
        获取书籍成效检验结果

        Args:
            book_id: 书籍ID
            user_id: 用户ID
            db: 数据库会话

        Returns:
            书籍成效检验响应
        """
        # 获取书籍的所有章节
        chapters = db.query(Chapter).filter(
            Chapter.book_id == book_id
        ).all()

        total_chapters = len(chapters)

        # 获取用户的所有进度
        progress_list = db.query(UserProgress).filter(
            UserProgress.user_id == user_id,
            UserProgress.book_id == book_id
        ).all()

        completed_chapters = sum(1 for p in progress_list if p.completed)

        # 统计所有问题和答案
        all_questions = db.query(Question).join(Chapter).filter(
            Chapter.book_id == book_id
        ).all()

        user_answers = db.query(UserAnswer).join(Question).join(Chapter).filter(
            Chapter.book_id == book_id,
            UserAnswer.user_id == user_id
        ).all()

        total_questions = len(all_questions)
        answered_questions = len(user_answers)
        correct_count = sum(1 for a in user_answers if a.is_correct)
        overall_score = correct_count / answered_questions if answered_questions > 0 else 0.0

        # 计算各章节得分
        chapter_scores = []
        for chapter in chapters:
            chapter_questions = [q for q in all_questions if q.chapter_id == chapter.id]
            chapter_answers = [a for a in user_answers if a.question.chapter_id == chapter.id]

            if chapter_answers:
                chapter_correct = sum(1 for a in chapter_answers if a.is_correct)
                chapter_score = chapter_correct / len(chapter_answers)
            else:
                chapter_score = 0.0

            chapter_scores.append({
                "chapter_id": chapter.id,
                "chapter_title": chapter.title,
                "score": chapter_score,
                "answered": len(chapter_answers),
                "total": len(chapter_questions)
            })

        # 识别薄弱点
        weak_points = []
        for score_info in chapter_scores:
            if score_info["score"] < 0.6 and score_info["answered"] > 0:
                weak_points.append(f"第{score_info['chapter_title']}")

        # 生成学习建议
        suggestions = self._generate_suggestions(
            average_score=overall_score,
            weak_points=weak_points,
            type_breakdown=None
        )

        return BookAssessmentResponse(
            book_id=book_id,
            total_chapters=total_chapters,
            completed_chapters=completed_chapters,
            total_questions=total_questions,
            answered_questions=answered_questions,
            overall_score=overall_score,
            chapter_scores=chapter_scores,
            weak_points=weak_points,
            suggestions=suggestions
        )

    def _generate_suggestions(
        self,
        average_score: float,
        weak_points: List[str],
        type_breakdown: Optional[dict] = None
    ) -> List[str]:
        """
        生成学习建议

        Args:
            average_score: 平均分
            weak_points: 薄弱点列表
            type_breakdown: 各类型得分情况

        Returns:
            学习建议列表
        """
        suggestions = []

        # 根据平均分给出总体建议
        if average_score >= 0.8:
            suggestions.append("你的表现非常出色！继续保持！")
        elif average_score >= 0.6:
            suggestions.append("你的表现不错，还有提升空间。")
        else:
            suggestions.append("建议你重新阅读相关内容，加深理解。")

        # 根据薄弱点给出具体建议
        if weak_points:
            if type_breakdown:
                # 如果有类型细分，给出针对性建议
                type_names = {
                    "factual": "事实性问题",
                    "comprehension": "理解性问题",
                    "critical": "思辨性问题"
                }

                for q_type in type_breakdown:
                    breakdown = type_breakdown[q_type]
                    if breakdown["score"] < 0.6:
                        type_name = type_names.get(q_type, q_type)
                        if q_type == "factual":
                            suggestions.append(f"在{type_name}上需要加强，建议仔细阅读原文，注意细节。")
                        elif q_type == "comprehension":
                            suggestions.append(f"在{type_name}上需要加强，建议多思考内容的含义和逻辑关系。")
                        elif q_type == "critical":
                            suggestions.append(f"在{type_name}上需要加强，建议尝试从不同角度思考问题。")
            else:
                # 如果没有类型细分，给出一般性建议
                suggestions.append(f"建议重点复习：{', '.join(weak_points)}")

        return suggestions
