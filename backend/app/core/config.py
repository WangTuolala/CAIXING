"""
应用配置模块 - 从 .env 读取
"""
import os
from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    APP_NAME: str = "跨模态图文检索系统"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = True
    DATABASE_URL: str = "sqlite:///./data/app.db"
    SECRET_KEY: str = "caixing-secret-key-change-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 1440
    UPLOAD_DIR: str = "./data/uploads"
    MAX_FILE_SIZE: int = 10485760
    FAISS_INDEX_PATH: str = "./data/faiss/index.faiss"
    FAISS_METADATA_PATH: str = "./data/faiss/metadata.pkl"
    CLIP_MODEL_NAME: str = "OFA-Sys/chinese-clip-vit-base-patch16"
    DEVICE: str = "cpu"
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        extra = "ignore"  # 忽略额外字段


def get_settings() -> Settings:
    """获取设置 - 直接创建不使用缓存，确保每次读取最新配置"""
    return Settings(_env_file=".env")


settings = get_settings()
