"""
FastAPI 应用入口
"""
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.core.database import init_db
from app.api import auth, search


@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期管理"""
    # 启动时执行 - 只初始化数据库
    print("正在初始化数据库...")
    init_db()
    
    print("应用启动完成! (模型将在首次使用时懒加载)")
    yield
    # 关闭时执行
    print("应用关闭")


# 创建 FastAPI 应用
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="基于 Chinese-CLIP 的跨模态图文智能检索系统",
    lifespan=lifespan
)

# 配置 CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册路由
app.include_router(auth.router, prefix="/api/v1")
app.include_router(search.router, prefix="/api/v1")


@app.get("/")
def root():
    """根路由"""
    return {
        "name": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "message": "欢迎使用跨模态图文检索系统"
    }


@app.get("/health")
def health_check():
    """健康检查"""
    from app.services import faiss_service
    faiss_index = faiss_service.get_faiss_index()
    
    # 检查模型是否已加载
    from app.services import clip_service
    model_loaded = clip_service._clip_model is not None
    
    return {
        "status": "healthy",
        "model_loaded": model_loaded,
        "model_name": settings.CLIP_MODEL_NAME,
        "index_stats": faiss_index.get_stats()
    }


@app.post("/model/load")
def load_model():
    """手动加载模型"""
    from app.services import clip_service
    try:
        clip_service.load_model(settings.CLIP_MODEL_NAME, settings.DEVICE)
        return {"message": "模型加载成功"}
    except Exception as e:
        return {"error": str(e)}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="127.0.0.1",
        port=8000,
        reload=settings.DEBUG
    )
