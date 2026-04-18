"""
问题生成服务测试脚本
"""
import asyncio
import sys
from pathlib import Path

# 添加项目路径
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.services.question_service import QuestionGenerator
from app.database import SessionLocal, engine
from app.models.models import Base, Chapter

# 初始化数据库
Base.metadata.create_all(bind=engine)


async def test_question_generation():
    """测试问题生成功能"""
    print("=" * 60)
    print("测试问题生成服务")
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

        # 创建问题生成器
        generator = QuestionGenerator()

        # 裁剪内容（用于测试）
        context = chapter.content[:1500]
        if len(chapter.content) > 1500:
            context += "\n...(已截断)"

        print(f"\n📝 开始生成问题...")
        print(f"   使用内容长度: {len(context)} 字符")

        # 生成事实性问题
        print(f"\n1️⃣ 生成事实性问题...")
        factual_questions = await generator.generate_factual_questions(
            context=context,
            difficulty=3,
            count=2
        )
        print(f"   ✅ 生成 {len(factual_questions)} 个事实性问题")
        for i, q in enumerate(factual_questions, 1):
            print(f"\n   问题 {i}:")
            print(f"   Q: {q['question']}")
            print(f"   A: {q['correct_answer'][:50]}...")

        # 生成理解性问题
        print(f"\n2️⃣ 生成理解性问题...")
        comprehension_questions = await generator.generate_comprehension_questions(
            context=context,
            difficulty=3,
            count=2
        )
        print(f"   ✅ 生成 {len(comprehension_questions)} 个理解性问题")
        for i, q in enumerate(comprehension_questions, 1):
            print(f"\n   问题 {i}:")
            print(f"   Q: {q['question']}")
            print(f"   A: {q['correct_answer'][:50]}...")

        # 生成思辨性问题
        print(f"\n3️⃣ 生成思辨性问题...")
        critical_questions = await generator.generate_critical_questions(
            context=context,
            difficulty=3,
            count=1
        )
        print(f"   ✅ 生成 {len(critical_questions)} 个思辨性问题")
        for i, q in enumerate(critical_questions, 1):
            print(f"\n   问题 {i}:")
            print(f"   Q: {q['question']}")
            print(f"   A: {q['correct_answer'][:50]}...")

        print(f"\n✅ 测试完成！")
        print(f"\n💡 提示: 可以通过API调用生成完整的问题")
        print(f"   POST /api/questions/generate")
        print(f"   {{\"chapter_id\": \"{chapter.id}\", \"types\": [\"factual\", \"comprehension\", \"critical\"]}}")

    except Exception as e:
        print(f"\n❌ 测试失败: {str(e)}")
        import traceback
        traceback.print_exc()

    finally:
        db.close()


if __name__ == "__main__":
    asyncio.run(test_question_generation())
