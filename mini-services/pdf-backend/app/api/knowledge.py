"""
知识卡片管理API
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
import logging

from app.database import get_db
from app.models.models import Chapter, KnowledgeCard
from app.schemas.schemas import (
    KnowledgeCardResponse,
    GenerateKnowledgeCardsRequest,
    GenerateKnowledgeCardsResponse,
    ExplainTextRequest,
    ExplainTextResponse,
    ExtractKeywordsRequest,
    ExtractKeywordsResponse
)
from app.services.knowledge_service import KnowledgeCardService

router = APIRouter(prefix="/knowledge", tags=["knowledge"])
logger = logging.getLogger(__name__)

# 知识卡片服务实例
knowledge_service = KnowledgeCardService()


@router.post("/generate", response_model=GenerateKnowledgeCardsResponse)
async def generate_knowledge_cards(
    request: GenerateKnowledgeCardsRequest,
    db: Session = Depends(get_db)
):
    """
    为指定章节生成知识卡片

    Args:
        request: 知识卡片生成请求
        db: 数据库会话

    Returns:
        生成结果
    """
    # 验证卡片类型
    valid_types = {"definition", "concept"}
    if request.card_type not in valid_types:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid card type: {request.card_type}. Must be one of {valid_types}"
        )

    # 验证书籍是否存在
    chapter = db.query(Chapter).filter(Chapter.id == request.chapter_id).first()
    if not chapter:
        raise HTTPException(status_code=404, detail="Chapter not found")

    logger.info(f"Generating knowledge cards for chapter {request.chapter_id}")
    logger.info(f"Keywords provided: {request.keywords}, User level: {request.user_level}")

    try:
        # 调用知识卡片生成服务
        result = await knowledge_service.generate_cards_for_chapter(
            chapter_id=request.chapter_id,
            db=db,
            keywords=request.keywords,
            user_level=request.user_level,
            card_type=request.card_type
        )

        if not result["success"]:
            return GenerateKnowledgeCardsResponse(
                success=False,
                chapter_id=request.chapter_id,
                cards_created=0,
                error=result.get("error", "Unknown error")
            )

        return GenerateKnowledgeCardsResponse(
            success=True,
            chapter_id=request.chapter_id,
            cards_created=result["cards_created"],
            cards=result["cards"],
            keywords_used=result["keywords_used"],
            message=f"成功生成 {result['cards_created']} 个知识卡片"
        )

    except Exception as e:
        logger.error(f"Error generating knowledge cards: {str(e)}")
        raise HTTPException(status_code=500, detail=f"知识卡片生成失败: {str(e)}")


@router.get("/", response_model=List[KnowledgeCardResponse])
def get_knowledge_cards(
    chapter_id: Optional[str] = None,
    card_type: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """
    获取知识卡片列表

    Args:
        chapter_id: 章节ID（可选）
        card_type: 卡片类型（可选）
        db: 数据库会话

    Returns:
        知识卡片列表
    """
    query = db.query(KnowledgeCard)

    if chapter_id:
        query = query.filter(KnowledgeCard.chapter_id == chapter_id)

    if card_type:
        # 验证卡片类型
        valid_types = {"definition", "concept", "example", "diagram"}
        if card_type not in valid_types:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid card type: {card_type}"
            )
        query = query.filter(KnowledgeCard.type == card_type)

    cards = query.order_by(KnowledgeCard.keyword).all()
    return cards


@router.get("/{card_id}", response_model=KnowledgeCardResponse)
def get_knowledge_card(card_id: str, db: Session = Depends(get_db)):
    """
    获取知识卡片详情

    Args:
        card_id: 卡片ID
        db: 数据库会话

    Returns:
        知识卡片详情
    """
    card = db.query(KnowledgeCard).filter(KnowledgeCard.id == card_id).first()

    if not card:
        raise HTTPException(status_code=404, detail="Knowledge card not found")

    return card


@router.get("/chapter/{chapter_id}", response_model=List[KnowledgeCardResponse])
def get_knowledge_cards_by_chapter(
    chapter_id: str,
    card_type: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """
    获取指定章节的所有知识卡片

    Args:
        chapter_id: 章节ID
        card_type: 卡片类型（可选）
        db: 数据库会话

    Returns:
        知识卡片列表
    """
    # 验证书籍是否存在
    chapter = db.query(Chapter).filter(Chapter.id == chapter_id).first()
    if not chapter:
        raise HTTPException(status_code=404, detail="Chapter not found")

    return knowledge_service.get_cards_by_chapter(
        chapter_id=chapter_id,
        db=db,
        card_type=card_type
    )


@router.post("/explain", response_model=ExplainTextResponse)
async def explain_text(
    request: ExplainTextRequest,
    db: Session = Depends(get_db)
):
    """
    为选中的文本生成即时解释

    Args:
        request: 解释请求
        db: 数据库会话

    Returns:
        解释结果
    """
    # 获取上下文
    context = ""
    if request.chapter_id:
        chapter = db.query(Chapter).filter(Chapter.id == request.chapter_id).first()
        if not chapter:
            raise HTTPException(status_code=404, detail="Chapter not found")
        context = chapter.content[:1000]  # 使用前1000字符作为上下文

    try:
        explanation = await knowledge_service.generator.generate_explanation(
            text=request.text,
            context=context,
            user_level=request.user_level
        )

        return ExplainTextResponse(
            success=True,
            explanation=explanation.get("explanation"),
            type=explanation.get("type"),
            simplified=explanation.get("simplified")
        )

    except Exception as e:
        logger.error(f"Error generating explanation: {str(e)}")
        return ExplainTextResponse(
            success=False,
            error=str(e)
        )


@router.post("/extract-keywords", response_model=ExtractKeywordsResponse)
async def extract_keywords(
    request: ExtractKeywordsRequest,
    db: Session = Depends(get_db)
):
    """
    从章节中提取关键词

    Args:
        request: 关键词提取请求
        db: 数据库会话

    Returns:
        提取的关键词列表
    """
    # 获取章节
    chapter = db.query(Chapter).filter(Chapter.id == request.chapter_id).first()
    if not chapter:
        raise HTTPException(status_code=404, detail="Chapter not found")

    try:
        # 裁剪内容
        context = chapter.content[:2000]
        if len(chapter.content) > 2000:
            context += "\n...(内容已截断)"

        # 提取关键词
        keywords = await knowledge_service.generator.extract_keywords(
            context=context,
            count=request.count
        )

        return ExtractKeywordsResponse(
            success=True,
            keywords=keywords
        )

    except Exception as e:
        logger.error(f"Error extracting keywords: {str(e)}")
        return ExtractKeywordsResponse(
            success=False,
            error=str(e)
        )


@router.delete("/{card_id}")
def delete_knowledge_card(card_id: str, db: Session = Depends(get_db)):
    """
    删除知识卡片

    Args:
        card_id: 卡片ID
        db: 数据库会话

    Returns:
        删除结果
    """
    card = db.query(KnowledgeCard).filter(KnowledgeCard.id == card_id).first()

    if not card:
        raise HTTPException(status_code=404, detail="Knowledge card not found")

    db.delete(card)
    db.commit()

    return {"success": True, "message": "知识卡片删除成功"}


@router.delete("/chapter/{chapter_id}")
def delete_knowledge_cards_by_chapter(chapter_id: str, db: Session = Depends(get_db)):
    """
    删除指定章节的所有知识卡片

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

    # 删除所有知识卡片
    deleted_count = db.query(KnowledgeCard).filter(KnowledgeCard.chapter_id == chapter_id).delete()
    db.commit()

    return {
        "success": True,
        "message": f"成功删除 {deleted_count} 个知识卡片"
    }
