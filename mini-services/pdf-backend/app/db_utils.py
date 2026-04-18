"""
数据库初始化和工具函数
"""
from app.database import engine, Base, SessionLocal
from app.models.models import Book, Chapter, Question, KnowledgeCard, UserAnswer, UserProgress, UserConfig


def init_db():
    """初始化数据库，创建所有表"""
    Base.metadata.create_all(bind=engine)
    print("数据库表创建成功！")


def reset_db():
    """重置数据库，删除所有表并重新创建"""
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    print("数据库重置成功！")


def get_db_session():
    """获取数据库会话"""
    return SessionLocal()


if __name__ == "__main__":
    # 当直接运行此文件时，初始化数据库
    init_db()
