"""
成效检验API
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
import logging

from app.database import get_db
from app.schemas.schemas import (
    SubmitAnswerRequest,
    SubmitAnswerResponse,
    ChapterAssessmentResponse,
    BookAssessmentResponse
)
from app.services.assessment_service import AssessmentService

router = APIRouter(prefix="/assessment", tags=["assessment"])
logger = logging.getLogger(__name__)

# 成效检验服务实例
assessment_service = AssessmentService()


@router.post("/submit", response_model=SubmitAnswerResponse)
async def submit_answer(
    request: SubmitAnswerRequest,
    db: Session = Depends(get_db)
):
    """
    提交答案并进行评估

    Args:
        request: 提交答案请求
        db: 数据库会话

    Returns:
        提交答案响应
    """
    try:
        result = await assessment_service.submit_answer(request, db)
        return result
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        logger.error(f"Error submitting answer: {str(e)}")
        raise HTTPException(status_code=500, detail=f"提交答案失败: {str(e)}")


@router.get("/chapter/{chapter_id}", response_model=ChapterAssessmentResponse)
def get_chapter_assessment(
    chapter_id: str,
    user_id: str,
    db: Session = Depends(get_db)
):
    """
    获取章节成效检验结果

    Args:
        chapter_id: 章节ID
        user_id: 用户ID
        db: 数据库会话

    Returns:
        章节成效检验响应
    """
    try:
        result = assessment_service.get_chapter_assessment(chapter_id, user_id, db)
        return result
    except Exception as e:
        logger.error(f"Error getting chapter assessment: {str(e)}")
        raise HTTPException(status_code=500, detail=f"获取章节成效检验失败: {str(e)}")


@router.get("/book/{book_id}", response_model=BookAssessmentResponse)
def get_book_assessment(
    book_id: str,
    user_id: str,
    db: Session = Depends(get_db)
):
    """
    获取书籍成效检验结果

    Args:
        book_id: 书籍ID
        user_id: 用户ID
        db: 数据库会话

    Returns:
        书籍成效检验响应
    """
    try:
        result = assessment_service.get_book_assessment(book_id, user_id, db)
        return result
    except Exception as e:
        logger.error(f"Error getting book assessment: {str(e)}")
        raise HTTPException(status_code=500, detail=f"获取书籍成效检验失败: {str(e)}")
