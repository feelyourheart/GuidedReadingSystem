"""
交互管理API
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
import logging

from app.database import get_db
from app.schemas.schemas import (
    InteractionCreate,
    InteractionUpdate,
    InteractionResponse
)
from app.services.interaction_service import InteractionService

router = APIRouter(prefix="/interactions", tags=["interactions"])
logger = logging.getLogger(__name__)

# 交互服务实例
interaction_service = InteractionService()


@router.post("/", response_model=InteractionResponse)
def create_interaction(
    interaction: InteractionCreate,
    db: Session = Depends(get_db)
):
    """
    创建交互记录

    Args:
        interaction: 交互数据
        db: 数据库会话

    Returns:
        交互响应
    """
    try:
        result = interaction_service.create_interaction(interaction, db)
        return result
    except Exception as e:
        logger.error(f"Error creating interaction: {str(e)}")
        raise HTTPException(status_code=500, detail=f"创建交互记录失败: {str(e)}")


@router.get("/", response_model=List[InteractionResponse])
def get_interactions(
    user_id: str,
    book_id: Optional[str] = None,
    chapter_id: Optional[str] = None,
    interaction_type: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """
    获取交互记录列表

    Args:
        user_id: 用户ID
        book_id: 书籍ID（可选）
        chapter_id: 章节ID（可选）
        interaction_type: 交互类型（可选）
        db: 数据库会话

    Returns:
        交互记录列表
    """
    try:
        result = interaction_service.get_interactions(
            user_id=user_id,
            book_id=book_id,
            chapter_id=chapter_id,
            interaction_type=interaction_type,
            db=db
        )
        return result
    except Exception as e:
        logger.error(f"Error getting interactions: {str(e)}")
        raise HTTPException(status_code=500, detail=f"获取交互记录失败: {str(e)}")


@router.put("/{interaction_id}", response_model=InteractionResponse)
def update_interaction(
    interaction_id: str,
    update: InteractionUpdate,
    db: Session = Depends(get_db)
):
    """
    更新交互记录

    Args:
        interaction_id: 交互ID
        update: 更新数据
        db: 数据库会话

    Returns:
        更新后的交互响应
    """
    try:
        result = interaction_service.update_interaction(interaction_id, update, db)
        if not result:
            raise HTTPException(status_code=404, detail="Interaction not found")
        return result
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error updating interaction: {str(e)}")
        raise HTTPException(status_code=500, detail=f"更新交互记录失败: {str(e)}")


@router.delete("/{interaction_id}")
def delete_interaction(
    interaction_id: str,
    db: Session = Depends(get_db)
):
    """
    删除交互记录

    Args:
        interaction_id: 交互ID
        db: 数据库会话

    Returns:
        删除结果
    """
    try:
        result = interaction_service.delete_interaction(interaction_id, db)
        if not result:
            raise HTTPException(status_code=404, detail="Interaction not found")
        return {"success": True, "message": "Interaction deleted successfully"}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting interaction: {str(e)}")
        raise HTTPException(status_code=500, detail=f"删除交互记录失败: {str(e)}")
