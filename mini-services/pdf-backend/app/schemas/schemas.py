"""
Pydantic schemas for API request/response validation
"""
from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime


# ============= Book Schemas =============
class BookBase(BaseModel):
    title: str
    author: Optional[str] = None


class BookCreate(BookBase):
    file_name: str


class BookUpdate(BaseModel):
    title: Optional[str] = None
    author: Optional[str] = None


class BookResponse(BookBase):
    id: str
    file_name: str
    file_path: str
    total_pages: int
    uploaded_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class BookWithChapters(BookResponse):
    chapters: List['ChapterResponse'] = []


# ============= Chapter Schemas =============
class ChapterBase(BaseModel):
    title: str
    chapter_num: int
    start_page: int
    end_page: int


class ChapterCreate(ChapterBase):
    content: str
    summary: Optional[str] = None


class ChapterUpdate(BaseModel):
    title: Optional[str] = None
    content: Optional[str] = None
    summary: Optional[str] = None


class ChapterResponse(ChapterBase):
    id: str
    book_id: str
    content: str
    summary: Optional[str] = None

    class Config:
        from_attributes = True


# ============= Question Schemas =============
class QuestionBase(BaseModel):
    type: str = Field(..., description="factual, comprehension, or critical")
    difficulty: int = Field(..., ge=1, le=5)
    question: str
    options: Optional[str] = None  # JSON string for multiple choice
    correct_answer: str
    explanation: Optional[str] = None


class QuestionCreate(QuestionBase):
    chapter_id: str


class QuestionResponse(QuestionBase):
    id: str
    chapter_id: str

    class Config:
        from_attributes = True


# ============= KnowledgeCard Schemas =============
class KnowledgeCardBase(BaseModel):
    keyword: str
    title: str
    content: str
    type: str = Field(..., description="definition, concept, example, diagram")
    related_text: Optional[str] = None


class KnowledgeCardCreate(KnowledgeCardBase):
    chapter_id: str


class KnowledgeCardResponse(KnowledgeCardBase):
    id: str
    chapter_id: str

    class Config:
        from_attributes = True


# ============= UserAnswer Schemas =============
class UserAnswerBase(BaseModel):
    user_id: str
    answer: str


class UserAnswerCreate(UserAnswerBase):
    question_id: str


class UserAnswerResponse(UserAnswerBase):
    id: str
    question_id: str
    is_correct: bool
    answered_at: datetime

    class Config:
        from_attributes = True


# ============= UserProgress Schemas =============
class UserProgressBase(BaseModel):
    user_id: str
    book_id: str
    chapter_id: str


class UserProgressCreate(UserProgressBase):
    current_page: int = 0


class UserProgressUpdate(BaseModel):
    current_page: Optional[int] = None
    completed: Optional[bool] = None
    score: Optional[float] = None


class UserProgressResponse(UserProgressBase):
    id: str
    current_page: int
    completed: bool
    score: Optional[float] = None
    started_at: datetime
    completed_at: Optional[datetime] = None

    class Config:
        from_attributes = True


# ============= UserConfig Schemas =============
class UserConfigBase(BaseModel):
    knowledge_level: int = Field(default=3, ge=1, le=5)
    question_difficulty: int = Field(default=3, ge=1, le=5)
    learning_goals: Optional[str] = None


class UserConfigCreate(UserConfigBase):
    user_id: str


class UserConfigUpdate(BaseModel):
    knowledge_level: Optional[int] = Field(default=None, ge=1, le=5)
    question_difficulty: Optional[int] = Field(default=None, ge=1, le=5)
    learning_goals: Optional[str] = None


class UserConfigResponse(UserConfigBase):
    id: str
    user_id: str

    class Config:
        from_attributes = True


# ============= PDF Parse Schemas =============
class PDFParseRequest(BaseModel):
    book_id: str
    extract_text: bool = True
    detect_chapters: bool = True
    generate_summary: bool = False


class PDFParseResponse(BaseModel):
    success: bool
    book_id: str
    chapters_created: int
    message: str
    chapters: List[ChapterResponse] = []


class PDFUploadResponse(BaseModel):
    success: bool
    book_id: str
    title: str
    author: Optional[str] = None
    total_pages: int
    message: str


# ============= Statistics Schemas =============
class UserStatistics(BaseModel):
    total_books: int
    completed_books: int
    total_questions: int
    average_score: float
    weak_points: List[str] = []


# ============= Question Generation Schemas =============
class GenerateQuestionsRequest(BaseModel):
    chapter_id: str
    types: List[str] = Field(
        default=["factual", "comprehension", "critical"],
        description="问题类型列表：factual, comprehension, critical"
    )
    count_per_type: int = Field(default=2, ge=1, le=5, description="每种类型的问题数量")
    difficulty: int = Field(default=3, ge=1, le=5, description="问题难度等级（1-5）")


class GenerateQuestionsResponse(BaseModel):
    success: bool
    chapter_id: str
    questions_created: int
    questions: List[QuestionResponse] = []
    message: Optional[str] = None
    error: Optional[str] = None


class QuestionDetailResponse(QuestionResponse):
    """问题详情（包含相关文本）"""
    related_text: Optional[str] = None


# ============= Knowledge Card Generation Schemas =============
class GenerateKnowledgeCardsRequest(BaseModel):
    chapter_id: str
    keywords: Optional[List[str]] = Field(
        default=None,
        description="关键词列表（不提供则自动提取）"
    )
    user_level: int = Field(default=3, ge=1, le=5, description="用户知识水平（1-5）")
    card_type: str = Field(
        default="definition",
        description="卡片类型：definition, concept"
    )


class GenerateKnowledgeCardsResponse(BaseModel):
    success: bool
    chapter_id: str
    cards_created: int
    cards: List[KnowledgeCardResponse] = []
    keywords_used: List[str] = []
    message: Optional[str] = None
    error: Optional[str] = None


# ============= Explanation Schemas =============
class ExplainTextRequest(BaseModel):
    text: str
    chapter_id: Optional[str] = None
    user_level: int = Field(default=3, ge=1, le=5, description="用户知识水平（1-5）")


class ExplainTextResponse(BaseModel):
    success: bool
    explanation: Optional[str] = None
    type: Optional[str] = None
    simplified: Optional[str] = None
    error: Optional[str] = None


class ExtractKeywordsRequest(BaseModel):
    chapter_id: str
    count: int = Field(default=5, ge=1, le=10, description="提取的关键词数量")


class ExtractKeywordsResponse(BaseModel):
    success: bool
    keywords: List[str] = []
    error: Optional[str] = None
