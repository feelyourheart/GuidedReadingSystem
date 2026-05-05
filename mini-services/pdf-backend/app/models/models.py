"""
数据库模型定义
与前端Prisma schema保持一致
"""
from sqlalchemy import Column, String, Integer, Float, Boolean, DateTime, ForeignKey, Text, JSON, UniqueConstraint
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base


class Book(Base):
    """书籍模型"""
    __tablename__ = "books"

    id = Column(String, primary_key=True, index=True)
    title = Column(String, nullable=False)
    author = Column(String, nullable=True)
    file_name = Column(String, nullable=False)
    file_path = Column(String, nullable=False)
    total_pages = Column(Integer, nullable=False)
    uploaded_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    # 关系
    chapters = relationship("Chapter", back_populates="book", cascade="all, delete-orphan")
    user_progress = relationship("UserProgress", back_populates="book", cascade="all, delete-orphan")


class Chapter(Base):
    """章节模型"""
    __tablename__ = "chapters"

    id = Column(String, primary_key=True, index=True)
    book_id = Column(String, ForeignKey("books.id", ondelete="CASCADE"), nullable=False)
    title = Column(String, nullable=False)
    chapter_num = Column(Integer, nullable=False)
    start_page = Column(Integer, nullable=False)
    end_page = Column(Integer, nullable=False)
    content = Column(Text, nullable=False)  # 提取的文本内容
    summary = Column(Text, nullable=True)  # AI生成的章节摘要

    # 关系
    book = relationship("Book", back_populates="chapters")
    questions = relationship("Question", back_populates="chapter", cascade="all, delete-orphan")
    knowledge_cards = relationship("KnowledgeCard", back_populates="chapter", cascade="all, delete-orphan")
    user_progress = relationship("UserProgress", back_populates="chapter", cascade="all, delete-orphan")


class Question(Base):
    """问题模型"""
    __tablename__ = "questions"

    id = Column(String, primary_key=True, index=True)
    chapter_id = Column(String, ForeignKey("chapters.id", ondelete="CASCADE"), nullable=False)

    type = Column(String, nullable=False)  # factual, comprehension, critical
    difficulty = Column(Integer, nullable=False)  # 1-5
    question = Column(Text, nullable=False)
    options = Column(Text, nullable=True)  # JSON格式，用于选择题
    correct_answer = Column(Text, nullable=False)
    explanation = Column(Text, nullable=True)  # AI生成的答案解析

    # 关系
    chapter = relationship("Chapter", back_populates="questions")
    answers = relationship("UserAnswer", back_populates="question", cascade="all, delete-orphan")


class KnowledgeCard(Base):
    """知识卡片模型"""
    __tablename__ = "knowledge_cards"

    id = Column(String, primary_key=True, index=True)
    chapter_id = Column(String, ForeignKey("chapters.id", ondelete="CASCADE"), nullable=False)

    keyword = Column(String, nullable=False)  # 触发关键词
    title = Column(String, nullable=False)
    content = Column(Text, nullable=False)
    type = Column(String, nullable=False)  # definition, concept, example, diagram
    related_text = Column(Text, nullable=True)  # 关联的原文段落

    # 关系
    chapter = relationship("Chapter", back_populates="knowledge_cards")


class UserAnswer(Base):
    """用户答题记录"""
    __tablename__ = "user_answers"

    id = Column(String, primary_key=True, index=True)
    question_id = Column(String, ForeignKey("questions.id", ondelete="CASCADE"), nullable=False)

    user_id = Column(String, nullable=False, index=True)
    answer = Column(Text, nullable=False)
    is_correct = Column(Boolean, nullable=False)
    answered_at = Column(DateTime(timezone=True), server_default=func.now())

    # 关系
    question = relationship("Question", back_populates="answers")


class UserProgress(Base):
    """用户进度"""
    __tablename__ = "user_progress"

    id = Column(String, primary_key=True, index=True)
    user_id = Column(String, nullable=False, index=True)
    book_id = Column(String, ForeignKey("books.id", ondelete="CASCADE"), nullable=False)
    chapter_id = Column(String, ForeignKey("chapters.id", ondelete="CASCADE"), nullable=False)

    current_page = Column(Integer, default=0)
    completed = Column(Boolean, default=False)
    score = Column(Float, nullable=True)  # 平均分
    started_at = Column(DateTime(timezone=True), server_default=func.now())
    completed_at = Column(DateTime(timezone=True), nullable=True)

    # 关系
    book = relationship("Book", back_populates="user_progress")
    chapter = relationship("Chapter", back_populates="user_progress")

    # 唯一约束
    __table_args__ = (
        UniqueConstraint('user_id', 'book_id', 'chapter_id', name='user_book_chapter_unique'),
    )


class UserConfig(Base):
    """用户配置"""
    __tablename__ = "user_configs"

    id = Column(String, primary_key=True, index=True)
    user_id = Column(String, unique=True, nullable=False, index=True)
    knowledge_level = Column(Integer, default=3)  # 1-5, 用户知识水平
    question_difficulty = Column(Integer, default=3)  # 1-5, 问题难度偏好
    learning_goals = Column(Text, nullable=True)  # 学习目标


class UserInteraction(Base):
    """用户交互记录"""
    __tablename__ = "user_interactions"

    id = Column(String, primary_key=True, index=True)
    user_id = Column(String, nullable=False, index=True)
    book_id = Column(String, ForeignKey("books.id", ondelete="CASCADE"), nullable=False)
    chapter_id = Column(String, ForeignKey("chapters.id", ondelete="CASCADE"), nullable=False)

    interaction_type = Column(String, nullable=False)  # highlight, note, question, answer, bookmark
    content = Column(Text, nullable=False)  # 交互内容
    position = Column(Integer, nullable=True)  # 在章节中的位置（字符数）

    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    # 关系
    book = relationship("Book")
    chapter = relationship("Chapter")
