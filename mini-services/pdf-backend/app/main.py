"""
FastAPI主应用
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api import books, chapters, questions, knowledge, assessment, interactions, reports
from app.db_utils import init_db

# 创建FastAPI应用实例
app = FastAPI(
    title="Guided Reading Backend API",
    description="AI-powered guided reading system backend service",
    version="1.0.0"
)

# 配置CORS（允许前端访问）
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 生产环境应该设置具体的域名
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册路由
app.include_router(books.router, prefix="/api")
app.include_router(chapters.router, prefix="/api")
app.include_router(questions.router, prefix="/api")
app.include_router(knowledge.router, prefix="/api")
app.include_router(assessment.router, prefix="/api")
app.include_router(interactions.router, prefix="/api")
app.include_router(reports.router, prefix="/api")


@app.on_event("startup")
async def startup_event():
    """应用启动时初始化数据库"""
    init_db()


@app.get("/")
async def root():
    """根路径"""
    return {
        "message": "Guided Reading Backend API",
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/health"
    }


@app.get("/health")
async def health_check():
    """健康检查接口"""
    return {
        "status": "healthy",
        "service": "pdf-backend"
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=3030)
