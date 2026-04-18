"""
知识卡片生成服务测试脚本
"""
import asyncio
import sys
from pathlib import Path

# 添加项目路径
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.services.knowledge_service import KnowledgeCardGenerator
from app.database import SessionLocal, engine
from app.models.models import Base, Chapter

# 初始化数据库
Base.metadata.create_all(bind=engine)


async def test_knowledge_card_generation():
    """测试知识卡片生成功能"""
    print("=" * 60)
    print("测试知识卡片生成服务")
    print("=" * 60)

    # 创建数据库会话
    db = SessionLocal()

    try:
        # 检查是否有章节
        chapter = db.query(Chapter).first()

        if not chapter:
            print("\n❌ 没有找到章节，请先上传PDF书籍")
            print("   可以通过 POST /api/books/upload 上传PDF")
            return

        print(f"\n✅ 找到章节: {chapter.title}")
        print(f"   章节ID: {chapter.id}")
        print(f"   内容长度: {len(chapter.content)} 字符")

        # 创建知识卡片生成器
        generator = KnowledgeCardGenerator()

        # 裁剪内容（用于测试）
        context = chapter.content[:1500]
        if len(chapter.content) > 1500:
            context += "\n...(已截断)"

        print(f"\n📝 开始测试...")

        # 测试1: 提取关键词
        print(f"\n1️⃣ 测试关键词提取...")
        keywords = await generator.extract_keywords(
            context=context,
            count=3
        )
        print(f"   ✅ 提取到 {len(keywords)} 个关键词:")
        for i, kw in enumerate(keywords, 1):
            print(f"      {i}. {kw}")

        if not keywords:
            print("\n⚠️  未提取到关键词，跳过后续测试")
            return

        # 测试2: 生成单个知识卡片
        print(f"\n2️⃣ 生成单个知识卡片（关键词: {keywords[0]}）...")
        card = await generator.generate_single_card(
            keyword=keywords[0],
            context=context,
            user_level=3
        )

        if card:
            print(f"   ✅ 知识卡片生成成功:")
            print(f"      标题: {card['title']}")
            print(f"      定义: {card.get('definition', 'N/A')[:80]}...")
            print(f"      内容: {card['content'][:100]}...")
            print(f"      例子: {card.get('example', 'N/A')[:80]}...")
        else:
            print(f"   ❌ 知识卡片生成失败")

        # 测试3: 批量生成知识卡片
        print(f"\n3️⃣ 批量生成知识卡片...")
        cards = await generator.generate_keyword_cards(
            context=context,
            keywords=keywords[:2],  # 只生成前2个
            user_level=3
        )
        print(f"   ✅ 生成 {len(cards)} 个知识卡片:")
        for i, c in enumerate(cards, 1):
            print(f"      {i}. {c['title']}: {c['content'][:50]}...")

        # 测试4: 生成文本解释
        print(f"\n4️⃣ 测试文本解释...")
        test_text = "人工智能" if "人工智能" in context else context[:20]
        explanation = await generator.generate_explanation(
            text=test_text,
            context=context,
            user_level=3
        )
        print(f"   ✅ 文本解释生成成功:")
        print(f"      文本: {test_text}")
        print(f"      类型: {explanation.get('type', 'N/A')}")
        print(f"      解释: {explanation.get('explanation', 'N/A')[:100]}...")

        print(f"\n✅ 所有测试完成！")
        print(f"\n💡 提示: 可以通过API调用生成完整的知识卡片")
        print(f"   POST /api/knowledge/generate")
        print(f"   {{\"chapter_id\": \"{chapter.id}\", \"user_level\": 3}}")

    except Exception as e:
        print(f"\n❌ 测试失败: {str(e)}")
        import traceback
        traceback.print_exc()

    finally:
        db.close()


if __name__ == "__main__":
    asyncio.run(test_knowledge_card_generation())
