"""
Pydantic schemas - 搜索功能
"""
from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime


# 文本搜图请求
class TextSearchRequest(BaseModel):
    query: str = Field(..., min_length=1, max_length=500)
    top_k: int = Field(default=10, ge=1, le=100)


# 图像搜文请求
class ImageSearchRequest(BaseModel):
    image_base64: str = Field(..., min_length=1)
    top_k: int = Field(default=10, ge=1, le=100)


# 单个搜索结果
class SearchResult(BaseModel):
    id: int
    score: float
    content: Optional[str] = None  # 文本内容（以图搜文时返回）
    filepath: Optional[str] = None  # 图像路径（以文搜图时返回）
    filename: Optional[str] = None
    description: Optional[str] = None
    tags: Optional[str] = None
    created_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True


# 搜索响应
class SearchResponse(BaseModel):
    query_type: str  # text2image 或 image2text
    results: List[SearchResult]
    total: int
    query: str


# 图像记录响应
class ImageRecordResponse(BaseModel):
    id: int
    filename: str
    original_filename: str
    filepath: str
    description: Optional[str] = None
    tags: Optional[str] = None
    file_size: Optional[int] = None
    created_at: datetime
    
    class Config:
        from_attributes = True


# 文本记录响应
class TextRecordResponse(BaseModel):
    id: int
    content: str
    title: Optional[str] = None
    created_at: datetime
    
    class Config:
        from_attributes = True


# 搜索历史响应
class SearchHistoryResponse(BaseModel):
    id: int
    query_type: str
    query_content: str
    result_count: int
    created_at: datetime
    
    class Config:
        from_attributes = True


# 收藏响应
class FavoriteResponse(BaseModel):
    id: int
    item_type: str
    item_id: int
    created_at: datetime
    
    class Config:
        from_attributes = True
