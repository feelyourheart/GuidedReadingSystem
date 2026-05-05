"""
交互服务
"""
import logging
import uuid
from typing import List, Optional
from sqlalchemy.orm import Session
from app.models.models import UserInteraction
from app.schemas.schemas import InteractionCreate, InteractionUpdate, InteractionResponse

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class InteractionService:
    """交互服务"""

    def create_interaction(
        self,
        interaction: InteractionCreate,
        db: Session
    ) -> InteractionResponse:
        """
        创建交互记录

        Args:
            interaction: 交互数据
            db: 数据库会话

        Returns:
            交互响应
        """
        try:
            db_interaction = UserInteraction(
                id=f"interaction_{uuid.uuid4().hex[:12]}",
                user_id=interaction.user_id,
                book_id=interaction.book_id,
                chapter_id=interaction.chapter_id,
                interaction_type=interaction.interaction_type,
                content=interaction.content,
                position=interaction.position
            )

            db.add(db_interaction)
            db.commit()
            db.refresh(db_interaction)

            logger.info(f"Created interaction: {db_interaction.id}")
            return InteractionResponse.model_validate(db_interaction)
        except Exception as e:
            logger.error(f"Error creating interaction: {str(e)}")
            db.rollback()
            raise

    def get_interactions(
        self,
        user_id: str,
        book_id: Optional[str] = None,
        chapter_id: Optional[str] = None,
        interaction_type: Optional[str] = None,
        db: Session = None
    ) -> List[InteractionResponse]:
        """
        获取交互记录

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
            query = db.query(UserInteraction).filter(
                UserInteraction.user_id == user_id
            )

            if book_id:
                query = query.filter(UserInteraction.book_id == book_id)

            if chapter_id:
                query = query.filter(UserInteraction.chapter_id == chapter_id)

            if interaction_type:
                query = query.filter(UserInteraction.interaction_type == interaction_type)

            interactions = query.order_by(
                UserInteraction.created_at.desc()
            ).all()

            return [InteractionResponse.model_validate(i) for i in interactions]
        except Exception as e:
            logger.error(f"Error getting interactions: {str(e)}")
            raise

    def update_interaction(
        self,
        interaction_id: str,
        update: InteractionUpdate,
        db: Session
    ) -> Optional[InteractionResponse]:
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
            interaction = db.query(UserInteraction).filter(
                UserInteraction.id == interaction_id
            ).first()

            if not interaction:
                return None

            if update.content is not None:
                interaction.content = update.content

            if update.position is not None:
                interaction.position = update.position

            db.commit()
            db.refresh(interaction)

            logger.info(f"Updated interaction: {interaction_id}")
            return InteractionResponse.model_validate(interaction)
        except Exception as e:
            logger.error(f"Error updating interaction: {str(e)}")
            db.rollback()
            raise

    def delete_interaction(
        self,
        interaction_id: str,
        db: Session
    ) -> bool:
        """
        删除交互记录

        Args:
            interaction_id: 交互ID
            db: 数据库会话

        Returns:
            是否成功删除
        """
        try:
            interaction = db.query(UserInteraction).filter(
                UserInteraction.id == interaction_id
            ).first()

            if not interaction:
                return False

            db.delete(interaction)
            db.commit()

            logger.info(f"Deleted interaction: {interaction_id}")
            return True
        except Exception as e:
            logger.error(f"Error deleting interaction: {str(e)}")
            db.rollback()
            raise
