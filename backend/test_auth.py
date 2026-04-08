"""
测试认证模块
"""
from datetime import timedelta
import sys
sys.path.insert(0, '.')

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.models.user import User
from app.core.security import verify_password, create_access_token, decode_token, get_current_user
from app.core.config import settings

# 创建数据库连接
engine = create_engine(r'sqlite:///C:/Users/Administrator/PycharmProjects/CAIXING/backend/data/app.db')
Session = sessionmaker(bind=engine)
db = Session()

# 测试1: 从数据库获取用户
user = db.query(User).filter(User.username == 'demo').first()
print(f"1. User from DB: id={user.id}, username={user.username}")

# 测试2: 验证密码
result = verify_password('demo123', user.password_hash)
print(f"2. Password verify: {result}")

# 测试3: 生成 token
token = create_access_token(
    data={"sub": user.id},
    expires_delta=timedelta(minutes=60)
)
print(f"3. Token generated: {token[:30]}...")

# 测试4: 解码 token
payload = decode_token(token)
print(f"4. Token payload: {payload}")
print(f"   sub = {payload.get('sub')}, type = {type(payload.get('sub'))}")

# 测试5: 用数据库查询用户
db_user = db.query(User).filter(User.id == payload.get('sub')).first()
print(f"5. User from DB by id: {db_user.username if db_user else 'NOT FOUND'}")
