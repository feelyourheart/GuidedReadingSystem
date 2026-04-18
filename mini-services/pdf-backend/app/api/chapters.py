"""
章节管理API
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app.models.models import Chapter, Book
from app.schemas.schemas import ChapterResponse, ChapterUpdate

router = APIRouter(prefix="/chapters", tags=["chapters"])


@router.get("/", response_model=List[ChapterResponse])
def get_chapters(
    book_id: str = None,
    db: Session = Depends(get_db)
):
    """
    获取章节列表

    Args:
        book_id: 书籍ID（可选，用于筛选特定书籍的章节）
        db: 数据库会话
    """
    query = db.query(Chapter)

    if book_id:
        query = query.filter(Chapter.book_id == book_id)

    chapters = query.order_by(Chapter.chapter_num).all()
    return chapters


@router.get("/{chapter_id}", response_model=ChapterResponse)
def get_chapter(chapter_id: str, db: Session = Depends(get_db)):
    """
    获取章节详情
    """
    chapter = db.query(Chapter).filter(Chapter.id == chapter_id).first()

    if not chapter:
        raise HTTPException(status_code=404, detail="章节不存在")

    return chapter


@router.put("/{chapter_id}", response_model=ChapterResponse)
def update_chapter(
    chapter_id: str,
    chapter_update: ChapterUpdate,
    db: Session = Depends(get_db)
):
    """
    更新章节信息（主要用于更新AI生成的摘要）
    """
    chapter = db.query(Chapter).filter(Chapter.id == chapter_id).first()

    if not chapter:
        raise HTTPException(status_code=404, detail="章节不存在")

    # 更新字段
    if chapter_update.title is not None:
        chapter.title = chapter_update.title
    if chapter_update.content is not None:
        chapter.content = chapter_update.content
    if chapter_update.summary is not None:
        chapter.summary = chapter_update.summary

    db.commit()
    db.refresh(chapter)

    return chapter


@router.get("/book/{book_id}", response_model=List[ChapterResponse])
def get_chapters_by_book(book_id: str, db: Session = Depends(get_db)):
    """
    获取指定书籍的所有章节
    """
    # 验证书籍是否存在
    book = db.query(Book).filter(Book.id == book_id).first()
    if not book:
        raise HTTPException(status_code=404, detail="书籍不存在")

    chapters = db.query(Chapter).filter(Chapter.book_id == book_id).order_by(Chapter.chapter_num).all()
    return chapters
