"""
问题管理API
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
import logging

from app.database import get_db
from app.models.models import Chapter, Question
from app.schemas.schemas import (
    QuestionResponse,
    QuestionDetailResponse,
    GenerateQuestionsRequest,
    GenerateQuestionsResponse
)
from app.services.question_service import QuestionService

router = APIRouter(prefix="/questions", tags=["questions"])
logger = logging.getLogger(__name__)

# 问题服务实例
question_service = QuestionService()


@router.post("/generate", response_model=GenerateQuestionsResponse)
async def generate_questions(
    request: GenerateQuestionsRequest,
    db: Session = Depends(get_db)
):
    """
    为指定章节生成问题

    Args:
        request: 问题生成请求
        db: 数据库会话

    Returns:
        生成结果
    """
    # 验证问题类型
    valid_types = {"factual", "comprehension", "critical"}
    for q_type in request.types:
        if q_type not in valid_types:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid question type: {q_type}. Must be one of {valid_types}"
            )

    # 验证书籍是否存在
    chapter = db.query(Chapter).filter(Chapter.id == request.chapter_id).first()
    if not chapter:
        raise HTTPException(status_code=404, detail="Chapter not found")

    logger.info(f"Generating questions for chapter {request.chapter_id}")
    logger.info(f"Types: {request.types}, Count per type: {request.count_per_type}, Difficulty: {request.difficulty}")

    try:
        # 调用问题生成服务
        result = await question_service.generate_questions_for_chapter(
            chapter_id=request.chapter_id,
            db=db,
            types=request.types,
            count_per_type=request.count_per_type,
            difficulty=request.difficulty
        )

        if not result["success"]:
            return GenerateQuestionsResponse(
                success=False,
                chapter_id=request.chapter_id,
                questions_created=0,
                error=result.get("error", "Unknown error")
            )

        return GenerateQuestionsResponse(
            success=True,
            chapter_id=request.chapter_id,
            questions_created=result["questions_created"],
            questions=result["questions"],
            message=f"成功生成 {result['questions_created']} 个问题"
        )

    except Exception as e:
        logger.error(f"Error generating questions: {str(e)}")
        raise HTTPException(status_code=500, detail=f"问题生成失败: {str(e)}")


@router.get("/", response_model=List[QuestionResponse])
def get_questions(
    chapter_id: Optional[str] = None,
    question_type: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """
    获取问题列表

    Args:
        chapter_id: 章节ID（可选）
        question_type: 问题类型（可选）
        db: 数据库会话

    Returns:
        问题列表
    """
    query = db.query(Question)

    if chapter_id:
        query = query.filter(Question.chapter_id == chapter_id)

    if question_type:
        # 验证问题类型
        valid_types = {"factual", "comprehension", "critical"}
        if question_type not in valid_types:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid question type: {question_type}"
            )
        query = query.filter(Question.type == question_type)

    questions = query.order_by(Question.difficulty, Question.id).all()
    return questions


@router.get("/{question_id}", response_model=QuestionDetailResponse)
def get_question(question_id: str, db: Session = Depends(get_db)):
    """
    获取问题详情

    Args:
        question_id: 问题ID
        db: 数据库会话

    Returns:
        问题详情
    """
    question = db.query(Question).filter(Question.id == question_id).first()

    if not question:
        raise HTTPException(status_code=404, detail="Question not found")

    return QuestionDetailResponse(
        id=question.id,
        chapter_id=question.chapter_id,
        type=question.type,
        difficulty=question.difficulty,
        question=question.question,
        options=question.options,
        correct_answer=question.correct_answer,
        explanation=question.explanation
    )


@router.get("/chapter/{chapter_id}", response_model=List[QuestionResponse])
def get_questions_by_chapter(
    chapter_id: str,
    question_type: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """
    获取指定章节的所有问题

    Args:
        chapter_id: 章节ID
        question_type: 问题类型（可选）
        db: 数据库会话

    Returns:
        问题列表
    """
    # 验证书籍是否存在
    chapter = db.query(Chapter).filter(Chapter.id == chapter_id).first()
    if not chapter:
        raise HTTPException(status_code=404, detail="Chapter not found")

    return question_service.get_questions_by_chapter(
        chapter_id=chapter_id,
        db=db,
        question_type=question_type
    )


@router.delete("/{question_id}")
def delete_question(question_id: str, db: Session = Depends(get_db)):
    """
    删除问题

    Args:
        question_id: 问题ID
        db: 数据库会话

    Returns:
        删除结果
    """
    question = db.query(Question).filter(Question.id == question_id).first()

    if not question:
        raise HTTPException(status_code=404, detail="Question not found")

    db.delete(question)
    db.commit()

    return {"success": True, "message": "问题删除成功"}


@router.delete("/chapter/{chapter_id}")
def delete_questions_by_chapter(chapter_id: str, db: Session = Depends(get_db)):
    """
    删除指定章节的所有问题

    Args:
        chapter_id: 章节ID
        db: 数据库会话

    Returns:
        删除结果
    """
    # 验证书籍是否存在
    chapter = db.query(Chapter).filter(Chapter.id == chapter_id).first()
    if not chapter:
        raise HTTPException(status_code=404, detail="Chapter not found")

    # 删除所有问题
    deleted_count = db.query(Question).filter(Question.chapter_id == chapter_id).delete()
    db.commit()

    return {
        "success": True,
        "message": f"成功删除 {deleted_count} 个问题"
    }
