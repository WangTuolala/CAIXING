"""
Pydantic schemas - 用户认证
"""
from pydantic import BaseModel, EmailStr, Field
from typing import Optional
from datetime import datetime


# 用户基础 schema
class UserBase(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    email: Optional[EmailStr] = None
    nickname: Optional[str] = None


# 注册请求
class UserCreate(UserBase):
    password: str = Field(..., min_length=6, max_length=100)


# 登录请求
class LoginRequest(BaseModel):
    username: str
    password: str


# 用户响应
class UserResponse(UserBase):
    id: int
    is_active: bool
    is_admin: bool
    created_at: datetime
    
    class Config:
        from_attributes = True


# Token 响应
class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


# Token 数据
class TokenData(BaseModel):
    user_id: Optional[int] = None
