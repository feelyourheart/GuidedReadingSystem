"""
知识卡片生成服务
基于z-ai-web-dev-sdk生成知识卡片
"""
import json
import re
import uuid
from typing import List, Dict, Optional, Literal
from sqlalchemy.orm import Session
from app.models.models import Chapter, KnowledgeCard
from app.services.zhipu_wrapper import get_zhipu_client, LLMResponse
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class KnowledgeCardGenerator:
    """知识卡片生成器"""

    def __init__(self, zhipu_client=None):
        """
        初始化知识卡片生成器

        Args:
            zhipu_client: 智谱AI客户端（可选）
        """
        self.zai = zhipu_client or get_zhipu_client()

    async def generate_keyword_cards(
        self,
        context: str,
        keywords: List[str],
        user_level: int = 3
    ) -> List[Dict]:
        """
        为给定的关键词生成知识卡片

        Args:
            context: 章节内容
            keywords: 关键词列表
            user_level: 用户知识水平（1-5）

        Returns:
            知识卡片列表
        """
        cards = []

        for keyword in keywords:
            try:
                card = await self.generate_single_card(
                    keyword=keyword,
                    context=context,
                    user_level=user_level
                )
                if card:
                    cards.append(card)
            except Exception as e:
                logger.error(f"Failed to generate card for keyword '{keyword}': {str(e)}")
                continue

        return cards

    async def generate_single_card(
        self,
        keyword: str,
        context: str,
        user_level: int = 3,
        card_type: Literal["definition", "concept"] = "definition"
    ) -> Optional[Dict]:
        """
        为单个关键词生成知识卡片

        Args:
            keyword: 关键词
            context: 上下文内容
            user_level: 用户知识水平（1-5）
            card_type: 卡片类型

        Returns:
            知识卡片数据
        """
        # 根据用户水平调整讲解风格
        if user_level >= 4:
            role = "领域专家"
            style = "使用专业但清晰的语言，深入浅出地解释，可以包含一些专业细节。"
        elif user_level >= 2:
            role = "经验丰富的教师"
            style = "用通俗易懂的语言解释，提供贴切的例子，帮助理解。"
        else:
            role = "友好的学习伙伴"
            style = "用最简单直接的语言解释，避免专业术语，用生活中的例子来说明。"

        prompt = f"""你是{role}，擅长{style}。

【关键词】{keyword}

【上下文】
{context}

【任务】
为该关键词生成一个清晰易懂的知识卡片。

【要求】
1. 提供简洁的定义（1-2句话）
2. 用简单直接的语言详细解释概念（2-3段）
3. 提供一个贴切的例子
4. 如果适用，说明与其他概念的关系
5. 语言风格要符合用户知识水平{user_level}/5
6. 卡片类型：{card_type}

【输出格式】
请严格按照以下JSON格式输出，不要包含其他文字：
{{
  "title": "{keyword}",
  "content": "详细解释内容（2-3段）",
  "example": "具体例子",
  "relatedConcepts": ["相关概念1", "相关概念2"],
  "definition": "简洁定义（1-2句话）"
}}"""

        response = await self.zai.chat_completion(
            prompt=prompt,
            system_prompt=f"你是一个专业的知识讲解者，{style}",
            thinking=False
        )

        if not response.success:
            logger.error(f"Failed to generate card for keyword '{keyword}': {response.error}")
            return None

        return self._parse_card(response.content, keyword, card_type)

    async def extract_keywords(
        self,
        context: str,
        count: int = 5
    ) -> List[str]:
        """
        从文本中提取关键概念/关键词

        Args:
            context: 文本内容
            count: 提取的关键词数量

        Returns:
            关键词列表
        """
        prompt = f"""请从以下文本中提取{count}个最重要的核心概念或关键词。

【文本】
{context}

【要求】
1. 识别文本中的核心概念、专业术语、关键名词
2. 提取最重要的{count}个
3. 关键词应该简洁，通常2-6个字

【输出格式】
请严格按照以下JSON格式输出，不要包含其他文字：
{{
  "keywords": ["关键词1", "关键词2", "关键词3", "关键词4", "关键词5"]
}}"""

        response = await self.zai.chat_completion(
            prompt=prompt,
            system_prompt="你是一个专业的文本分析专家，擅长识别核心概念。",
            thinking=False
        )

        if not response.success:
            logger.error(f"Failed to extract keywords: {response.error}")
            return []

        try:
            # 尝试提取JSON部分
            json_match = re.search(r'\{[\s\S]*\}', response.content)
            if json_match:
                content = json_match.group(0)
            else:
                content = response.content

            data = json.loads(content)

            if "keywords" not in data:
                logger.warning("No 'keywords' key in response")
                return []

            return data["keywords"][:count]

        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse keywords JSON: {str(e)}")
            logger.error(f"Content: {response.content}")
            return []
        except Exception as e:
            logger.error(f"Error parsing keywords: {str(e)}")
            return []

    async def generate_explanation(
        self,
        text: str,
        context: str,
        user_level: int = 3
    ) -> Dict:
        """
        为选中的文本生成即时解释

        Args:
            text: 用户选中的文本
            context: 上下文内容
            user_level: 用户知识水平

        Returns:
            解释数据
        """
        # 根据用户水平调整讲解风格
        if user_level >= 4:
            style = "深入浅出地解释，可以包含一些专业细节。"
        elif user_level >= 2:
            style = "用通俗易懂的语言解释，提供贴切的例子。"
        else:
            style = "用最简单直接的语言解释，避免专业术语。"

        prompt = f"""用户选中了以下文本，请为其生成即时解释。

【选中的文本】{text}

【上下文】
{context}

【任务】
为选中的文本生成清晰的解释。

【要求】
1. {style}
2. 解释要简洁明了
3. 如果是术语，提供定义
4. 如果是句子，解释其含义
5. 语言风格符合用户知识水平{user_level}/5

【输出格式】
请严格按照以下JSON格式输出，不要包含其他文字：
{{
  "explanation": "解释内容（1-3段）",
  "type": "术语/句子/概念",
  "simplified": "更简化的版本（可选）"
}}"""

        response = await self.zai.chat_completion(
            prompt=prompt,
            system_prompt=f"你是一个专业的知识讲解者，{style}",
            thinking=False
        )

        if not response.success:
            logger.error(f"Failed to generate explanation: {response.error}")
            return {
                "explanation": "无法生成解释，请稍后重试。",
                "type": "unknown",
                "simplified": None
            }

        try:
            # 尝试提取JSON部分
            json_match = re.search(r'\{[\s\S]*\}', response.content)
            if json_match:
                content = json_match.group(0)
            else:
                content = response.content

            data = json.loads(content)
            return data

        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse explanation JSON: {str(e)}")
            return {
                "explanation": response.content[:500],
                "type": "unknown",
                "simplified": None
            }

    def _parse_card(self, content: str, keyword: str, card_type: str) -> Optional[Dict]:
        """
        解析AI返回的知识卡片JSON

        Args:
            content: AI返回的内容
            keyword: 关键词
            card_type: 卡片类型

        Returns:
            解析后的卡片数据
        """
        try:
            # 尝试提取JSON部分
            json_match = re.search(r'\{[\s\S]*\}', content)
            if json_match:
                content = json_match.group(0)

            data = json.loads(content)

            return {
                "keyword": keyword,
                "title": data.get("title", keyword),
                "content": data.get("content", ""),
                "example": data.get("example", ""),
                "related_concepts": data.get("relatedConcepts", []),
                "definition": data.get("definition", ""),
                "type": card_type
            }

        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse card JSON: {str(e)}")
            logger.error(f"Content: {content}")
            return None
        except Exception as e:
            logger.error(f"Error parsing card: {str(e)}")
            return None


class KnowledgeCardService:
    """知识卡片服务"""

    def __init__(self):
        """初始化知识卡片服务"""
        self.generator = KnowledgeCardGenerator()

    async def generate_cards_for_chapter(
        self,
        chapter_id: str,
        db: Session,
        keywords: List[str] = None,
        user_level: int = 3,
        card_type: Literal["definition", "concept"] = "definition"
    ) -> Dict:
        """
        为章节生成知识卡片

        Args:
            chapter_id: 章节ID
            db: 数据库会话
            keywords: 关键词列表（可选，不提供则自动提取）
            user_level: 用户知识水平（1-5）
            card_type: 卡片类型

        Returns:
            生成结果
        """
        # 获取章节
        chapter = db.query(Chapter).filter(Chapter.id == chapter_id).first()
        if not chapter:
            return {
                "success": False,
                "error": "Chapter not found"
            }

        # 裁剪过长的内容（限制在2000字符以内）
        context = chapter.content[:2000]
        if len(chapter.content) > 2000:
            context += "\n...(内容已截断)"

        # 如果没有提供关键词，自动提取
        if not keywords:
            logger.info(f"Extracting keywords for chapter {chapter_id}")
            keywords = await self.generator.extract_keywords(
                context=context,
                count=5
            )

            if not keywords:
                return {
                    "success": False,
                    "error": "Failed to extract keywords"
                }

        logger.info(f"Generating {len(keywords)} knowledge cards for chapter {chapter_id}")

        # 生成知识卡片
        cards = await self.generator.generate_keyword_cards(
            context=context,
            keywords=keywords,
            user_level=user_level
        )

        # 保存到数据库
        saved_cards = []
        for card_data in cards:
            card = KnowledgeCard(
                id=f"card_{uuid.uuid4().hex[:12]}",
                chapter_id=chapter_id,
                keyword=card_data["keyword"],
                title=card_data["title"],
                content=card_data["content"],
                type=card_type
            )
            db.add(card)
            saved_cards.append(card)

        db.commit()

        # 刷新以获取生成的ID
        for card in saved_cards:
            db.refresh(card)

        return {
            "success": True,
            "chapter_id": chapter_id,
            "cards_created": len(saved_cards),
            "cards": saved_cards,
            "keywords_used": keywords
        }

    def get_cards_by_chapter(
        self,
        chapter_id: str,
        db: Session,
        card_type: Optional[str] = None
    ) -> List[KnowledgeCard]:
        """
        获取章节的知识卡片列表

        Args:
            chapter_id: 章节ID
            db: 数据库会话
            card_type: 卡片类型（可选）

        Returns:
            知识卡片列表
        """
        query = db.query(KnowledgeCard).filter(KnowledgeCard.chapter_id == chapter_id)

        if card_type:
            query = query.filter(KnowledgeCard.type == card_type)

        return query.order_by(KnowledgeCard.keyword).all()

    def get_card(self, card_id: str, db: Session) -> Optional[KnowledgeCard]:
        """
        获取知识卡片详情

        Args:
            card_id: 卡片ID
            db: 数据库会话

        Returns:
            知识卡片对象
        """
        return db.query(KnowledgeCard).filter(KnowledgeCard.id == card_id).first()
