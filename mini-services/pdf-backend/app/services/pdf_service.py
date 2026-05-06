"""
PDF解析服务 - 文本提取和章节识别
"""
import pdfplumber
import re
import json
from typing import List, Dict, Tuple, Optional
from pathlib import Path
from sqlalchemy.orm import Session
from app.models.models import Book, Chapter


class PDFParser:
    """PDF解析器"""

    def __init__(self, file_path: str):
        """
        初始化PDF解析器

        Args:
            file_path: PDF文件路径
        """
        self.file_path = file_path
        self.pdf = None

    def open(self):
        """打开PDF文件"""
        self.pdf = pdfplumber.open(self.file_path)

    def close(self):
        """关闭PDF文件"""
        if self.pdf:
            self.pdf.close()

    def get_page_count(self) -> int:
        """获取PDF页数"""
        if not self.pdf:
            self.open()
        return len(self.pdf.pages)

    def extract_text_from_page(self, page_num: int) -> str:
        """
        从指定页面提取文本

        Args:
            page_num: 页码（从0开始）

        Returns:
            提取的文本内容
        """
        if not self.pdf:
            self.open()

        page = self.pdf.pages[page_num]
        text = page.extract_text()
        return text if text else ""

    def extract_all_text(self) -> Dict[int, str]:
        """
        提取所有页面的文本

        Returns:
            字典：{页码: 文本内容}
        """
        if not self.pdf:
            self.open()

        all_text = {}
        for i, page in enumerate(self.pdf.pages):
            text = page.extract_text()
            all_text[i] = text if text else ""

        return all_text

    def detect_metadata(self) -> Dict[str, Optional[str]]:
        """
        从PDF元数据中提取信息

        Returns:
            包含标题、作者等信息的字典
        """
        if not self.pdf:
            self.open()

        metadata = self.pdf.metadata or {}
        return {
            "title": metadata.get("Title"),
            "author": metadata.get("Author"),
            "subject": metadata.get("Subject"),
            "creator": metadata.get("Creator"),
        }

    def detect_chapters(self, all_text: Optional[Dict[int, str]] = None) -> List[Dict]:
        """
        自动检测章节

        Args:
            all_text: 所有页面的文本（可选，如果不提供则重新提取）

        Returns:
            章节列表：[{"title": "章节标题", "start_page": 起始页, "end_page": 结束页}]
        """
        if not self.pdf:
            self.open()

        if all_text is None:
            all_text = self.extract_all_text()

        chapters = []

        # 常见的章节标题模式
        chapter_patterns = [
            r'^第[一二三四五六七八九十百千\d]+章',  # 第X章
            r'^Chapter\s+\d+',  # Chapter X
            r'^\d+\.\s+.+',  # 1. 标题
            r'^第[一二三四五六七八九十百千\d]+节',  # 第X节
            r'^PART\s+[A-Z0-9]+',  # PART X
            r'^第[一二三四五六七八九十百千\d]+篇',  # 第X篇
        ]

        current_chapter = None

        for page_num in sorted(all_text.keys()):
            text = all_text[page_num]
            if not text:
                continue

            lines = text.split('\n')

            for line in lines:
                line = line.strip()

                # 检查是否匹配章节标题
                for pattern in chapter_patterns:
                    if re.match(pattern, line, re.IGNORECASE):
                        # 保存上一个章节
                        if current_chapter:
                            current_chapter["end_page"] = page_num - 1
                            # 确保章节至少有一页
                            if current_chapter["end_page"] < current_chapter["start_page"]:
                                current_chapter["end_page"] = current_chapter["start_page"]
                            chapters.append(current_chapter)

                        # 开始新章节
                        current_chapter = {
                            "title": line,
                            "start_page": page_num,
                            "end_page": page_num  # 先设置默认值
                        }
                        break

        # 保存最后一个章节
        if current_chapter:
            current_chapter["end_page"] = self.get_page_count() - 1
            chapters.append(current_chapter)

        # 如果没有检测到章节，创建一个默认章节
        if not chapters:
            chapters.append({
                "title": "第1章 全文",
                "start_page": 0,
                "end_page": self.get_page_count() - 1
            })

        return chapters

    def extract_chapter_content(self, start_page: int, end_page: int) -> str:
        """
        提取指定章节的文本内容

        Args:
            start_page: 起始页
            end_page: 结束页

        Returns:
            章节文本内容
        """
        if not self.pdf:
            self.open()

        content_parts = []
        for page_num in range(start_page, end_page + 1):
            if page_num < len(self.pdf.pages):
                text = self.extract_text_from_page(page_num)
                content_parts.append(text)

        return "\n\n".join(content_parts)

    def create_chapters_in_db(
        self,
        book_id: str,
        db: Session,
        chapter_info: List[Dict]
    ) -> List[Chapter]:
        """
        在数据库中创建章节记录

        Args:
            book_id: 书籍ID
            db: 数据库会话
            chapter_info: 章节信息列表

        Returns:
            创建的Chapter对象列表
        """
        chapters = []

        for idx, info in enumerate(chapter_info, start=1):
            # 提取章节内容
            content = self.extract_chapter_content(
                info["start_page"],
                info["end_page"]
            )

            # 创建Chapter对象
            chapter = Chapter(
                id=f"chapter_{book_id}_{idx}",
                book_id=book_id,
                title=info["title"],
                chapter_num=idx,
                start_page=info["start_page"],
                end_page=info["end_page"],
                content=content,
                summary=None  # 后续由AI生成
            )

            db.add(chapter)
            chapters.append(chapter)

        db.commit()

        # 刷新以获取生成的ID
        for chapter in chapters:
            db.refresh(chapter)

        return chapters


class PDFService:
    """PDF服务 - 协调PDF解析和数据库操作"""

    def __init__(self, upload_dir: str = "./uploads"):
        """
        初始化PDF服务

        Args:
            upload_dir: 文件上传目录
        """
        self.upload_dir = Path(upload_dir)
        self.upload_dir.mkdir(exist_ok=True)

    async def parse_pdf(
        self,
        file_path: str,
        book_id: str,
        title: Optional[str] = None,
        author: Optional[str] = None,
        db: Optional[Session] = None
    ) -> Dict:
        """
        解析PDF并创建书籍和章节记录

        Args:
            file_path: PDF文件路径
            book_id: 书籍ID
            title: 书籍标题（可选）
            author: 作者（可选）
            db: 数据库会话（可选）

        Returns:
            解析结果字典
        """
        try:
            # 创建解析器
            parser = PDFParser(file_path)
            parser.open()

            # 获取总页数
            total_pages = parser.get_page_count()

            # 提取元数据
            metadata = parser.detect_metadata()
            # 优先使用传入的title（包括空字符串），其次是PDF元数据，最后使用文件名作为默认值
            final_title = title if title is not None else (metadata.get("title") or Path(file_path).stem)
            final_author = author if author is not None else metadata.get("author")

            # 检测章节
            all_text = parser.extract_all_text()
            chapters_info = parser.detect_chapters(all_text)

            parser.close()

            result = {
                "success": True,
                "book_id": book_id,
                "title": final_title,
                "author": final_author,
                "total_pages": total_pages,
                "chapters_count": len(chapters_info),
                "chapters_info": chapters_info
            }

            # 如果提供了数据库会话，创建书籍和章节记录
            if db:
                # 创建书籍记录
                book = Book(
                    id=book_id,
                    title=final_title,
                    author=final_author,
                    file_name=Path(file_path).name,
                    file_path=file_path,
                    total_pages=total_pages
                )
                db.add(book)

                # 创建章节记录
                chapters = parser.create_chapters_in_db(book_id, db, chapters_info)

                db.commit()
                db.refresh(book)

                result["book"] = book
                result["chapters"] = chapters

            return result

        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "message": f"PDF解析失败: {str(e)}"
            }
