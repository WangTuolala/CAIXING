"""
搜索 API 路由
"""
import os
import base64
import numpy as np
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime

from app.core.config import settings
from app.core.database import get_db
from app.core.security import get_current_user
from app.models.user import User, ImageRecord, TextRecord, SearchHistory, Favorite
from app.schemas.search import (
    TextSearchRequest, 
    ImageSearchRequest, 
    SearchResponse, 
    SearchResult,
    SearchHistoryResponse,
    FavoriteResponse
)
from app.services import clip_service, faiss_service

router = APIRouter(prefix="/search", tags=["搜索"])


# ==================== 核心检索功能 ====================

@router.post("/text2image", response_model=SearchResponse)
def text_search_images(
    request: TextSearchRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    以文搜图 - 输入文本描述，检索匹配的图像
    """
    try:
        # 1. 提取文本特征
        text_features = clip_service.extract_text_features(request.query)
        
        # 2. 在 FAISS 索引中搜索
        faiss_index = faiss_service.get_faiss_index()
        results = faiss_index.search_with_metadata(text_features, top_k=request.top_k)
        
        # 3. 过滤只返回图像类型的记录
        image_results = [r for r in results if r.get('type') == 'image']
        
        # 4. 保存搜索历史
        history = SearchHistory(
            user_id=current_user.id,
            query_type="text2image",
            query_content=request.query,
            result_count=len(image_results)
        )
        db.add(history)
        db.commit()
        
        return SearchResponse(
            query_type="text2image",
            query=request.query,
            results=[SearchResult(**{
                'id': r['record_id'],
                'score': r['score'],
                'filepath': r.get('filepath'),
                'filename': r.get('filename'),
                'description': r.get('description'),
                'tags': r.get('tags'),
                'created_at': r.get('created_at')
            }) for r in image_results],
            total=len(image_results)
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"搜索失败: {str(e)}")


@router.post("/image2text", response_model=SearchResponse)
def image_search_texts(
    request: ImageSearchRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    以图搜文 - 上传图像，检索关联的文本描述
    """
    try:
        # 1. 提取图像特征
        image_features = clip_service.extract_image_features(request.image_base64)
        
        # 2. 在 FAISS 索引中搜索
        faiss_index = faiss_service.get_faiss_index()
        results = faiss_index.search_with_metadata(image_features, top_k=request.top_k)
        
        # 3. 过滤只返回文本类型的记录
        text_results = [r for r in results if r.get('type') == 'text']
        
        # 4. 保存搜索历史
        history = SearchHistory(
            user_id=current_user.id,
            query_type="image2text",
            query_content=request.image_base64[:100],  # 截取避免过长
            result_count=len(text_results)
        )
        db.add(history)
        db.commit()
        
        return SearchResponse(
            query_type="image2text",
            query="[图像]",
            results=[SearchResult(**{
                'id': r['record_id'],
                'score': r['score'],
                'content': r.get('content'),
                'title': r.get('title')
            }) for r in text_results],
            total=len(text_results)
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"搜索失败: {str(e)}")


@router.post("/image2image", response_model=SearchResponse)
def image_search_images(
    request: ImageSearchRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    以图搜图 - 上传图像，检索相似的图像
    """
    try:
        # 1. 提取图像特征
        image_features = clip_service.extract_image_features(request.image_base64)
        
        # 2. 在 FAISS 索引中搜索
        faiss_index = faiss_service.get_faiss_index()
        results = faiss_index.search_with_metadata(image_features, top_k=request.top_k)
        
        # 3. 过滤只返回图像类型的记录
        image_results = [r for r in results if r.get('type') == 'image']
        
        # 4. 保存搜索历史
        history = SearchHistory(
            user_id=current_user.id,
            query_type="image2image",
            query_content=request.image_base64[:100],
            result_count=len(image_results)
        )
        db.add(history)
        db.commit()
        
        return SearchResponse(
            query_type="image2image",
            query="[图像]",
            results=[SearchResult(**{
                'id': r['record_id'],
                'score': r['score'],
                'filepath': r.get('filepath'),
                'filename': r.get('filename'),
                'description': r.get('description'),
                'tags': r.get('tags')
            }) for r in image_results],
            total=len(image_results)
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"搜索失败: {str(e)}")


# ==================== 数据管理功能 ====================

@router.post("/upload/image")
async def upload_image(
    file: UploadFile = File(...),
    description: str = Form(None),
    tags: str = Form(None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """上传图像"""
    try:
        # 保存文件
        upload_dir = os.path.join(settings.UPLOAD_DIR, "images", str(current_user.id))
        os.makedirs(upload_dir, exist_ok=True)
        
        # 生成唯一文件名
        import uuid
        ext = os.path.splitext(file.filename)[1]
        filename = f"{uuid.uuid4()}{ext}"
        filepath = os.path.join(upload_dir, filename)
        
        # 写入文件
        content = await file.read()
        with open(filepath, "wb") as f:
            f.write(content)
        
        # 提取图像特征
        image_features = clip_service.extract_image_features(filepath)
        
        # 保存数据库记录
        record = ImageRecord(
            user_id=current_user.id,
            filename=filename,
            original_filename=file.filename,
            filepath=filepath,
            description=description,
            tags=tags,
            file_size=len(content)
        )
        db.add(record)
        db.commit()
        db.refresh(record)
        
        # 添加到 FAISS 索引
        faiss_index = faiss_service.get_faiss_index()
        metadata = [{
            'type': 'image',
            'record_id': record.id,
            'filepath': filepath,
            'filename': filename,
            'original_filename': file.filename,
            'description': description,
            'tags': tags,
            'user_id': current_user.id,
            'created_at': record.created_at.isoformat() if record.created_at else datetime.now().isoformat()
        }]
        faiss_index.add_vectors(image_features.reshape(1, -1), metadata)
        faiss_index.save()
        
        return {
            "id": record.id,
            "filename": filename,
            "message": "图像上传成功，已添加到索引"
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"上传失败: {str(e)}")


@router.post("/upload/text")
def upload_text(
    content: str = Form(...),
    title: str = Form(None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """上传文本"""
    try:
        # 提取文本特征
        text_features = clip_service.extract_text_features(content)
        
        # 保存数据库记录
        record = TextRecord(
            user_id=current_user.id,
            content=content,
            title=title
        )
        db.add(record)
        db.commit()
        db.refresh(record)
        
        # 添加到 FAISS 索引
        faiss_index = faiss_service.get_faiss_index()
        metadata = [{
            'type': 'text',
            'record_id': record.id,
            'content': content,
            'title': title,
            'user_id': current_user.id,
            'created_at': record.created_at.isoformat() if record.created_at else datetime.now().isoformat()
        }]
        faiss_index.add_vectors(text_features.reshape(1, -1), metadata)
        faiss_index.save()
        
        return {
            "id": record.id,
            "message": "文本上传成功，已添加到索引"
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"上传失败: {str(e)}")


# ==================== 历史与收藏功能 ====================

@router.get("/history", response_model=List[SearchHistoryResponse])
def get_search_history(
    skip: int = 0,
    limit: int = 20,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取搜索历史"""
    history = db.query(SearchHistory).filter(
        SearchHistory.user_id == current_user.id
    ).order_by(SearchHistory.created_at.desc()).offset(skip).limit(limit).all()
    return history


@router.get("/history/{history_id}", response_model=SearchHistoryResponse)
def delete_search_history(
    history_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """删除单条搜索历史"""
    history = db.query(SearchHistory).filter(
        SearchHistory.id == history_id,
        SearchHistory.user_id == current_user.id
    ).first()
    
    if not history:
        raise HTTPException(status_code=404, detail="记录不存在")
    
    db.delete(history)
    db.commit()
    return {"message": "删除成功"}


@router.get("/favorites", response_model=List[FavoriteResponse])
def get_favorites(
    skip: int = 0,
    limit: int = 20,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取收藏夹"""
    favorites = db.query(Favorite).filter(
        Favorite.user_id == current_user.id
    ).order_by(Favorite.created_at.desc()).offset(skip).limit(limit).all()
    return favorites


@router.post("/favorite")
def add_favorite(
    item_type: str = Form(...),
    item_id: int = Form(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """添加收藏"""
    # 检查是否已收藏
    existing = db.query(Favorite).filter(
        Favorite.user_id == current_user.id,
        Favorite.item_type == item_type,
        Favorite.item_id == item_id
    ).first()
    
    if existing:
        return {"message": "已经收藏过"}
    
    favorite = Favorite(
        user_id=current_user.id,
        item_type=item_type,
        item_id=item_id
    )
    db.add(favorite)
    db.commit()
    
    return {"message": "收藏成功"}


@router.delete("/favorite/{favorite_id}")
def delete_favorite(
    favorite_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """取消收藏"""
    favorite = db.query(Favorite).filter(
        Favorite.id == favorite_id,
        Favorite.user_id == current_user.id
    ).first()
    
    if not favorite:
        raise HTTPException(status_code=404, detail="收藏记录不存在")
    
    db.delete(favorite)
    db.commit()
    return {"message": "取消收藏成功"}


# ==================== 索引管理 ====================

@router.get("/index/stats")
def get_index_stats():
    """获取索引统计信息"""
    faiss_index = faiss_service.get_faiss_index()
    return faiss_index.get_stats()


@router.post("/index/rebuild")
def rebuild_index(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """重建索引（需要管理员权限）"""
    if not current_user.is_admin:
        raise HTTPException(status_code=403, detail="需要管理员权限")
    
    # 获取所有图像记录
    images = db.query(ImageRecord).all()
    texts = db.query(TextRecord).all()
    
    vectors = []
    metadata = []
    
    # 处理图像
    for img in images:
        try:
            features = clip_service.extract_image_features(img.filepath)
            vectors.append(features)
            metadata.append({
                'type': 'image',
                'record_id': img.id,
                'filepath': img.filepath,
                'filename': img.filename,
                'description': img.description,
                'tags': img.tags,
                'user_id': img.user_id,
                'created_at': img.created_at.isoformat() if img.created_at else None
            })
        except Exception as e:
            print(f"处理图像失败 {img.id}: {e}")
    
    # 处理文本
    for txt in texts:
        try:
            features = clip_service.extract_text_features(txt.content)
            vectors.append(features)
            metadata.append({
                'type': 'text',
                'record_id': txt.id,
                'content': txt.content,
                'title': txt.title,
                'user_id': txt.user_id,
                'created_at': txt.created_at.isoformat() if txt.created_at else None
            })
        except Exception as e:
            print(f"处理文本失败 {txt.id}: {e}")
    
    if vectors:
        vectors_array = np.array(vectors)
        faiss_index = faiss_service.rebuild_index(vectors_array, metadata)
        return {"message": f"索引重建成功，共 {len(vectors)} 条记录"}
    
    return {"message": "没有数据可索引"}
