"""
数据库连接模块
"""
import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

# 直接定义数据库路径
DB_PATH = r"C:\Users\Administrator\PycharmProjects\CAIXING\backend\data\app.db"
DB_DIR = os.path.dirname(DB_PATH)

# 确保目录存在
os.makedirs(DB_DIR, exist_ok=True)

# 创建引擎 - 使用绝对路径
DATABASE_URL = f"sqlite:///{DB_PATH}"
engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False},
    echo=False
)

# 创建会话工厂
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# 创建基类
Base = declarative_base()


def get_db():
    """获取数据库会话"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db():
    """初始化数据库"""
    from app.models.user import User, ImageRecord, TextRecord, SearchHistory, Favorite
    Base.metadata.create_all(bind=engine)
    print("数据库初始化完成")
