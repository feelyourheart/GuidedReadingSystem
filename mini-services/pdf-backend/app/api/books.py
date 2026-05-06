"""
书籍管理API
"""
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from sqlalchemy.orm import Session
from typing import List, Optional
import shutil
from pathlib import Path
import uuid

from app.database import get_db
from app.models.models import Book, Chapter
from app.schemas.schemas import (
    BookResponse,
    BookWithChapters,
    ChapterResponse,
    PDFUploadResponse,
    PDFParseResponse,
    PDFParseRequest
)
from app.services.pdf_service import PDFService

router = APIRouter(prefix="/books", tags=["books"])

# 创建上传目录
UPLOAD_DIR = Path("./uploads")
UPLOAD_DIR.mkdir(exist_ok=True)

# PDF服务实例
pdf_service = PDFService(upload_dir=str(UPLOAD_DIR))


@router.post("/upload", response_model=PDFUploadResponse)
async def upload_book(
    file: UploadFile = File(...),
    title: Optional[str] = Form(None),
    author: Optional[str] = Form(None),
    db: Session = Depends(get_db)
):
    """
    上传PDF书籍

    Args:
        file: PDF文件
        title: 书籍标题（可选）
        author: 作者（可选）
        db: 数据库会话

    Returns:
        上传结果
    """
    # 验证文件类型
    if not file.filename.endswith('.pdf'):
        raise HTTPException(status_code=400, detail="只支持PDF文件")

    # 生成唯一的文件名
    book_id = str(uuid.uuid4())
    file_extension = Path(file.filename).suffix
    new_filename = f"{book_id}{file_extension}"
    file_path = UPLOAD_DIR / new_filename

    # 保存文件
    try:
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"文件保存失败: {str(e)}")

    # 解析PDF
    parse_result = await pdf_service.parse_pdf(
        file_path=str(file_path),
        book_id=book_id,
        title=title,
        author=author,
        db=db
    )

    if not parse_result["success"]:
        # 删除已保存的文件
        if file_path.exists():
            file_path.unlink()
        raise HTTPException(status_code=500, detail=parse_result.get("error", "PDF解析失败"))

    return PDFUploadResponse(
        success=True,
        book_id=book_id,
        title=parse_result["title"],
        author=parse_result["author"],
        total_pages=parse_result["total_pages"],
        message=f"书籍上传成功，共检测到{parse_result['chapters_count']}个章节"
    )


@router.get("/", response_model=List[BookWithChapters])
def get_books(db: Session = Depends(get_db)):
    """
    获取所有书籍列表（包含章节）
    """
    books = db.query(Book).all()
    result = []
    for book in books:
        # 获取该书籍的章节列表
        chapters = db.query(Chapter).filter(Chapter.book_id == book.id).order_by(Chapter.chapter_num).all()
        result.append(BookWithChapters(
            id=book.id,
            title=book.title,
            author=book.author,
            file_name=book.file_name,
            file_path=book.file_path,
            total_pages=book.total_pages,
            uploaded_at=book.uploaded_at,
            updated_at=book.updated_at,
            chapters=chapters
        ))
    return result


@router.get("/{book_id}", response_model=BookWithChapters)
def get_book(book_id: str, db: Session = Depends(get_db)):
    """
    获取书籍详情（包含章节列表）
    """
    book = db.query(Book).filter(Book.id == book_id).first()

    if not book:
        raise HTTPException(status_code=404, detail="书籍不存在")

    # 获取章节列表
    chapters = db.query(Chapter).filter(Chapter.book_id == book_id).order_by(Chapter.chapter_num).all()

    return BookWithChapters(
        id=book.id,
        title=book.title,
        author=book.author,
        file_name=book.file_name,
        file_path=book.file_path,
        total_pages=book.total_pages,
        uploaded_at=book.uploaded_at,
        updated_at=book.updated_at,
        chapters=chapters
    )


@router.delete("/{book_id}")
def delete_book(book_id: str, db: Session = Depends(get_db)):
    """
    删除书籍
    """
    book = db.query(Book).filter(Book.id == book_id).first()

    if not book:
        raise HTTPException(status_code=404, detail="书籍不存在")

    # 删除PDF文件
    file_path = Path(book.file_path)
    if file_path.exists():
        file_path.unlink()

    # 删除数据库记录（会级联删除相关的章节）
    db.delete(book)
    db.commit()

    return {"success": True, "message": "书籍删除成功"}
