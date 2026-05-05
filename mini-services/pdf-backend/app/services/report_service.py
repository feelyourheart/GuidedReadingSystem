"""
学习报告服务
"""
import logging
from typing import List, Dict
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.models.models import Book, Chapter, Question, UserAnswer, UserInteraction, UserProgress
from app.schemas.schemas import (
    GenerateReportRequest,
    GenerateReportResponse,
    BookReport,
    ChapterReport
)
from app.services.zhipu_wrapper import get_zhipu_client

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ReportService:
    """学习报告服务"""

    def __init__(self):
        """初始化学习报告服务"""
        self.zhipu_client = get_zhipu_client()

    async def generate_report(
        self,
        request: GenerateReportRequest,
        db: Session
    ) -> GenerateReportResponse:
        """
        生成学习报告

        Args:
            request: 生成报告请求
            db: 数据库会话

        Returns:
            生成报告响应
        """
        try:
            # 获取书籍信息
            book = db.query(Book).filter(
                Book.id == request.book_id
            ).first()

            if not book:
                return GenerateReportResponse(
                    success=False,
                    error="Book not found"
                )

            # 获取所有章节
            chapters = db.query(Chapter).filter(
                Chapter.book_id == request.book_id
            ).order_by(Chapter.chapter_num).all()

            # 生成章节报告
            chapter_reports = []
            for chapter in chapters:
                report = self._generate_chapter_report(
                    chapter=chapter,
                    user_id=request.user_id,
                    db=db,
                    include_interactions=request.include_interactions
                )
                chapter_reports.append(report)

            # 计算整体统计
            total_time_spent = sum(r.time_spent for r in chapter_reports)
            total_questions = sum(r.questions_answered for r in chapter_reports)
            total_correct = sum(int(r.correct_rate * r.questions_answered) for r in chapter_reports if r.questions_answered > 0)
            overall_score = total_correct / total_questions if total_questions > 0 else 0.0

            # 获取用户进度
            progress_list = db.query(UserProgress).filter(
                UserProgress.user_id == request.user_id,
                UserProgress.book_id == request.book_id
            ).all()

            completed_chapters = sum(1 for p in progress_list if p.completed)
            overall_progress = completed_chapters / len(chapters) if chapters else 0.0

            # 生成优势、改进建议和学习建议
            strengths, improvements, recommendations = await self._generate_recommendations(
                book=book,
                chapter_reports=chapter_reports,
                overall_score=overall_score,
                db=db
            )

            # 构建报告
            report = BookReport(
                book_id=book.id,
                book_title=book.title,
                total_time_spent=total_time_spent,
                total_chapters=len(chapters),
                completed_chapters=completed_chapters,
                overall_progress=overall_progress,
                overall_score=overall_score,
                chapter_reports=chapter_reports if request.include_chapters else [],
                strengths=strengths,
                improvements=improvements,
                recommendations=recommendations
            )

            return GenerateReportResponse(
                success=True,
                report=report
            )

        except Exception as e:
            logger.error(f"Error generating report: {str(e)}")
            return GenerateReportResponse(
                success=False,
                error=str(e)
            )

    def _generate_chapter_report(
        self,
        chapter: Chapter,
        user_id: str,
        db: Session,
        include_interactions: bool
    ) -> ChapterReport:
        """
        生成章节报告

        Args:
            chapter: 章节对象
            user_id: 用户ID
            db: 数据库会话
            include_interactions: 是否包含交互分析

        Returns:
            章节报告
        """
        # 获取答题情况
        answers = db.query(UserAnswer).join(Question).filter(
            Question.chapter_id == chapter.id,
            UserAnswer.user_id == user_id
        ).all()

        questions_answered = len(answers)
        correct_count = sum(1 for a in answers if a.is_correct)
        correct_rate = correct_count / questions_answered if questions_answered > 0 else 0.0

        # 获取交互次数
        interactions_count = 0
        if include_interactions:
            interactions_count = db.query(UserInteraction).filter(
                UserInteraction.user_id == user_id,
                UserInteraction.chapter_id == chapter.id
            ).count()

        # 获取学习时长（从用户进度中获取）
        progress = db.query(UserProgress).filter(
            UserProgress.user_id == user_id,
            UserProgress.chapter_id == chapter.id
        ).first()

        time_spent = 0  # 默认值，实际应该从其他数据源计算

        # 识别知识点和薄弱点
        knowledge_points = self._extract_knowledge_points(chapter.content)
        weak_points = self._identify_weak_points(answers, chapter.content)

        return ChapterReport(
            chapter_id=chapter.id,
            chapter_title=chapter.title,
            time_spent=time_spent,
            questions_answered=questions_answered,
            correct_rate=correct_rate,
            interactions_count=interactions_count,
            knowledge_points=knowledge_points,
            weak_points=weak_points
        )

    def _extract_knowledge_points(self, content: str) -> List[str]:
        """
        从章节内容中提取知识点

        Args:
            content: 章节内容

        Returns:
            知识点列表
        """
        # 简单实现：提取关键词
        # 实际应用中可以使用AI提取
        import re

        # 提取可能的关键词（专业术语、概念等）
        # 这里使用简单的规则：提取连续的大写字母开头的词组
        pattern = r'[A-Z][a-zA-Z]+(?:\s+[A-Z][a-zA-Z]+)*'
        matches = re.findall(pattern, content)

        # 去重并限制数量
        unique_matches = list(set(matches))[:5]
        return unique_matches

    def _identify_weak_points(
        self,
        answers: List[UserAnswer],
        content: str
    ) -> List[str]:
        """
        识别薄弱点

        Args:
            answers: 答案列表
            content: 章节内容

        Returns:
            薄弱点列表
        """
        weak_points = []

        # 统计错误答案的问题类型
        type_errors = {}
        for answer in answers:
            if not answer.is_correct:
                q_type = answer.question.type
                type_errors[q_type] = type_errors.get(q_type, 0) + 1

        # 识别薄弱类型
        type_names = {
            "factual": "事实性知识",
            "comprehension": "理解能力",
            "critical": "思辨能力"
        }

        for q_type, count in type_errors.items():
            if count >= 2:  # 错误2次以上认为是薄弱点
                weak_points.append(type_names.get(q_type, q_type))

        return weak_points

    async def _generate_recommendations(
        self,
        book: Book,
        chapter_reports: List[ChapterReport],
        overall_score: float,
        db: Session
    ) -> tuple[List[str], List[str], List[str]]:
        """
        生成学习建议

        Args:
            book: 书籍对象
            chapter_reports: 章节报告列表
            overall_score: 整体得分
            db: 数据库会话

        Returns:
            (优势列表, 改进建议列表, 学习建议列表)
        """
        # 收集所有薄弱点
        all_weak_points = []
        for report in chapter_reports:
            all_weak_points.extend(report.weak_points)

        # 统计薄弱点频率
        weak_point_freq = {}
        for point in all_weak_points:
            weak_point_freq[point] = weak_point_freq.get(point, 0) + 1

        # 识别主要薄弱点
        main_weak_points = [
            point for point, freq in weak_point_freq.items()
            if freq >= 2
        ]

        # 使用AI生成个性化建议
        prompt = f"""请为以下学习情况生成学习建议：

书籍：{book.title}
整体得分：{overall_score:.2%}
主要薄弱点：{', '.join(main_weak_points) if main_weak_points else '无明显薄弱点'}

请生成：
1. 3条优势（即使得分不高，也要找出积极的一面）
2. 3条需要改进的地方
3. 3条具体的学习建议

请以JSON格式返回，格式如下：
{{
  "strengths": ["优势1", "优势2", "优势3"],
  "improvements": ["改进1", "改进2", "改进3"],
  "recommendations": ["建议1", "建议2", "建议3"]
}}"""

        try:
            response = await self.zhipu_client.chat_completion(
                prompt=prompt,
                system_prompt="你是一个专业的学习顾问，擅长分析学习情况并提供个性化建议。"
            )

            if response.success and response.content:
                import json
                import re

                # 尝试提取JSON
                json_match = re.search(r'\{[\s\S]*\}', response.content)
                if json_match:
                    data = json.loads(json_match.group(0))
                    return (
                        data.get("strengths", []),
                        data.get("improvements", []),
                        data.get("recommendations", [])
                    )
        except Exception as e:
            logger.error(f"Error generating AI recommendations: {str(e)}")

        # 返回默认建议
        if overall_score >= 0.8:
            return (
                ["学习态度认真", "理解能力强", "基础知识扎实"],
                ["可以尝试更有挑战性的内容"],
                ["继续保持学习热情", "尝试将所学知识应用到实践中", "可以尝试教别人来巩固知识"]
            )
        elif overall_score >= 0.6:
            return (
                ["有一定的理解能力", "学习态度积极"],
                ["需要加强细节记忆", "需要提高思辨能力"],
                ["多回顾错题", "加强基础知识的巩固", "尝试多角度思考问题"]
            )
        else:
            return (
                ["愿意尝试学习"],
                ["基础知识需要加强", "理解能力有待提高"],
                ["重新阅读相关内容", "多做练习题", "寻求老师或同学的帮助"]
            )
