"""
Chinese-CLIP 模型服务
"""
import os
import numpy as np
from typing import Tuple, List, Optional
import torch
from PIL import Image
import base64
import io

# 全局模型变量
_clip_model = None
_clip_processor = None


def load_model(model_name: str = "OFA-Sys/chinese-clip-vit-base-patch16", device: str = "cuda"):
    """加载 Chinese-CLIP 模型"""
    global _clip_model, _clip_processor
    
    if _clip_model is not None:
        return _clip_model, _clip_processor
    
    print(f"正在加载 Chinese-CLIP 模型: {model_name}")
    
    try:
        from transformers import ChineseCLIPProcessor, ChineseCLIPModel
        
        # 加载模型和处理器
        _clip_processor = ChineseCLIPProcessor.from_pretrained(model_name)
        _clip_model = ChineseCLIPModel.from_pretrained(model_name)
        
        # 设置设备
        _device = torch.device(device if torch.cuda.is_available() else "cpu")
        _clip_model.to(_device)
        _clip_model.eval()
        
        print(f"模型已加载到设备: {_device}")
        return _clip_model, _clip_processor
        
    except Exception as e:
        print(f"模型加载失败: {e}")
        raise


def get_model():
    """获取已加载的模型"""
    global _clip_model, _clip_processor
    if _clip_model is None:
        from app.core.config import settings
        load_model(settings.CLIP_MODEL_NAME, settings.DEVICE)
    return _clip_model, _clip_processor


def extract_image_features(image_source) -> np.ndarray:
    """
    提取图像特征向量
    
    Args:
        image_source: PIL Image, 图像路径(str), 或 base64 编码的图像(str)
    
    Returns:
        numpy array: 512维特征向量
    """
    model, processor = get_model()
    device = next(model.parameters()).device
    
    # 处理不同类型的输入
    if isinstance(image_source, str):
        # 可能是路径或 base64
        if image_source.startswith('data:image') or len(image_source) > 1000:
            # Base64 编码的图像
            image_source = image_source.split(',')[-1]  # 移除 data:image/xxx;base64, 前缀
            image_data = base64.b64decode(image_source)
            image = Image.open(io.BytesIO(image_data)).convert('RGB')
        else:
            # 图像文件路径
            image = Image.open(image_source).convert('RGB')
    elif isinstance(image_source, Image.Image):
        image = image_source.convert('RGB')
    else:
        raise ValueError("不支持的图像类型")
    
    # 提取特征
    inputs = processor(images=image, return_tensors="pt")
    inputs = {k: v.to(device) for k, v in inputs.items()}
    
    with torch.no_grad():
        image_features = model.get_image_features(**inputs)
        # 归一化
        image_features = image_features / image_features.norm(p=2, dim=-1, keepdim=True)
    
    return image_features.cpu().numpy()[0]


def extract_text_features(text: str) -> np.ndarray:
    """
    提取文本特征向量
    
    Args:
        text: 文本字符串
    
    Returns:
        numpy array: 512维特征向量
    """
    model, processor = get_model()
    device = next(model.parameters()).device
    
    # 提取特征
    inputs = processor(text=text, return_tensors="pt")
    inputs = {k: v.to(device) for k, v in inputs.items()}
    
    with torch.no_grad():
        text_features = model.get_text_features(**inputs)
        # 归一化
        text_features = text_features / text_features.norm(p=2, dim=-1, keepdim=True)
    
    return text_features.cpu().numpy()[0]


def compute_similarity(features1: np.ndarray, features2: np.ndarray) -> float:
    """
    计算两个特征向量之间的余弦相似度
    
    Args:
        features1: 特征向量1
        features2: 特征向量2
    
    Returns:
        float: 相似度分数 (0-1)
    """
    # 归一化后点积即余弦相似度
    similarity = np.dot(features1, features2)
    return float(similarity)


def compute_similarity_batch(query_features: np.ndarray, 
                             database_features: np.ndarray) -> np.ndarray:
    """
    批量计算相似度
    
    Args:
        query_features: 查询特征向量 (n, 512)
        database_features: 数据库特征向量 (m, 512)
    
    Returns:
        numpy array: 相似度分数 (n, m)
    """
    # 归一化
    query_norm = query_features / np.linalg.norm(query_features, axis=1, keepdims=True)
    database_norm = database_features / np.linalg.norm(database_features, axis=1, keepdims=True)
    
    # 计算余弦相似度
    similarities = np.dot(query_norm, database_norm.T)
    return similarities


if __name__ == "__main__":
    # 测试代码
    print("测试 Chinese-CLIP 模型...")
    
    # 测试文本特征提取
    text_features = extract_text_features("一只可爱的猫咪")
    print(f"文本特征维度: {text_features.shape}")
    
    # 测试图像特征提取 (使用测试图像)
    test_image_path = "./data/test.jpg"
    if os.path.exists(test_image_path):
        image_features = extract_image_features(test_image_path)
        print(f"图像特征维度: {image_features.shape}")
        
        # 测试相似度计算
        similarity = compute_similarity(text_features, image_features)
        print(f"文本-图像相似度: {similarity}")
    
    print("测试完成!")
