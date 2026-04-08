"""
FAISS 向量检索服务
"""
import os
import pickle
import numpy as np
import faiss
from typing import List, Tuple, Optional, Dict, Any
from datetime import datetime


class FaissIndex:
    """FAISS 索引管理器"""
    
    def __init__(self, dimension: int = 512, index_path: str = None, metadata_path: str = None):
        """
        初始化 FAISS 索引
        
        Args:
            dimension: 向量维度 (Chinese-CLIP 为 512)
            index_path: 索引文件保存路径
            metadata_path: 元数据文件保存路径
        """
        self.dimension = dimension
        self.index_path = index_path
        self.metadata_path = metadata_path
        self.index: Optional[faiss.Index] = None
        self.metadata: List[Dict[str, Any]] = []  # 元数据列表
        self.is_trained = False
        
    def create_index(self, index_type: str = "IVF_FLAT", nlist: int = 100):
        """
        创建索引
        
        Args:
            index_type: 索引类型 (IVF_FLAT, HNSW, Flat)
            nlist: IVF_FLAT 的聚类中心数量
        """
        if index_type == "Flat":
            # 精确搜索（适合小数据集）
            self.index = faiss.IndexFlatL2(self.dimension)
        elif index_type == "IVF_FLAT":
            # 倒排索引 + 精确重排
            quantizer = faiss.IndexFlatL2(self.dimension)
            self.index = faiss.IndexIVFFlat(quantizer, self.dimension, nlist)
        elif index_type == "HNSW":
            # 分层导航小世界图（高速搜索）
            self.index = faiss.IndexHNSWFlat(self.dimension, 32)  # 32 是每个节点的连接数
        else:
            raise ValueError(f"不支持的索引类型: {index_type}")
        
        print(f"已创建 {index_type} 索引")
        
    def train(self, vectors: np.ndarray):
        """
        训练索引（IVF 类型需要）
        
        Args:
            vectors: 训练向量 (n, dimension)
        """
        if self.index.is_trained:
            print("索引已经训练过")
            return
            
        print(f"开始训练索引，使用 {len(vectors)} 个向量...")
        self.index.train(vectors.astype(np.float32))
        self.is_trained = True
        print("索引训练完成")
        
    def add_vectors(self, vectors: np.ndarray, metadata: List[Dict[str, Any]]):
        """
        添加向量到索引
        
        Args:
            vectors: 特征向量 (n, dimension)
            metadata: 对应的元数据列表
        """
        if self.index is None:
            self.create_index()
            
        # 如果是 IVF 索引且未训练，先训练
        if not self.is_trained and vectors.shape[0] > 0:
            self.train(vectors)
        
        # 添加向量
        vectors = vectors.astype(np.float32)
        self.index.add(vectors)
        
        # 添加元数据
        start_id = len(self.metadata)
        for i, meta in enumerate(metadata):
            meta['vector_id'] = start_id + i
            meta['added_at'] = datetime.now().isoformat()
        self.metadata.extend(metadata)
        
        print(f"已添加 {len(vectors)} 个向量，总计 {self.index.ntotal}")
        
    def search(self, query_vector: np.ndarray, top_k: int = 10) -> Tuple[np.ndarray, np.ndarray]:
        """
        搜索最近邻
        
        Args:
            query_vector: 查询向量 (dimension,) 或 (n, dimension)
            top_k: 返回前 k 个结果
        
        Returns:
            distances: 距离数组
            indices: 索引数组
        """
        if self.index is None or self.index.ntotal == 0:
            return np.array([]), np.array([])
            
        # 处理单查询向量
        if query_vector.ndim == 1:
            query_vector = query_vector.reshape(1, -1)
            
        query_vector = query_vector.astype(np.float32)
        
        # 搜索
        distances, indices = self.index.search(query_vector, top_k)
        
        return distances, indices
        
    def search_with_metadata(self, query_vector: np.ndarray, top_k: int = 10) -> List[Dict[str, Any]]:
        """
        搜索并返回元数据
        
        Args:
            query_vector: 查询向量
            top_k: 返回前 k 个结果
        
        Returns:
            包含相似度分数和元数据的列表
        """
        distances, indices = self.search(query_vector, top_k)
        
        results = []
        for dist, idx in zip(distances[0], indices[0]):
            if idx >= 0 and idx < len(self.metadata):
                result = self.metadata[idx].copy()
                # 将距离转换为相似度 (L2距离越小越相似)
                result['score'] = 1 / (1 + dist)
                result['distance'] = float(dist)
                result['vector_id'] = int(idx)
                results.append(result)
                
        return results
        
    def save(self):
        """保存索引到文件"""
        if self.index is not None:
            os.makedirs(os.path.dirname(self.index_path) if self.index_path else "./data/faiss", exist_ok=True)
            
            if self.index_path:
                faiss.write_index(self.index, self.index_path)
                print(f"索引已保存到: {self.index_path}")
            
            if self.metadata_path:
                with open(self.metadata_path, 'wb') as f:
                    pickle.dump(self.metadata, f)
                print(f"元数据已保存到: {self.metadata_path}")
                
    def load(self) -> bool:
        """从文件加载索引"""
        if not self.index_path or not os.path.exists(self.index_path):
            return False
            
        try:
            self.index = faiss.read_index(self.index_path)
            print(f"索引已从 {self.index_path} 加载，包含 {self.index.ntotal} 个向量")
            
            if self.metadata_path and os.path.exists(self.metadata_path):
                with open(self.metadata_path, 'rb') as f:
                    self.metadata = pickle.load(f)
                print(f"元数据已加载，包含 {len(self.metadata)} 条记录")
                
            return True
        except Exception as e:
            print(f"加载索引失败: {e}")
            return False
            
    def get_stats(self) -> Dict[str, Any]:
        """获取索引统计信息"""
        return {
            "total_vectors": self.index.ntotal if self.index else 0,
            "dimension": self.dimension,
            "is_trained": self.is_trained,
            "index_type": type(self.index).__name__ if self.index else None,
            "metadata_count": len(self.metadata)
        }


# 全局索引实例
_index: Optional[FaissIndex] = None


def get_faiss_index() -> FaissIndex:
    """获取 FAISS 索引实例"""
    global _index
    if _index is None:
        from app.core.config import settings
        _index = FaissIndex(
            dimension=512,
            index_path=settings.FAISS_INDEX_PATH,
            metadata_path=settings.FAISS_METADATA_PATH
        )
        # 尝试加载已有索引
        _index.load()
    return _index


def rebuild_index(vectors: np.ndarray, metadata: List[Dict[str, Any]], index_type: str = "IVF_FLAT"):
    """重建索引"""
    global _index
    from app.core.config import settings
    
    _index = FaissIndex(
        dimension=512,
        index_path=settings.FAISS_INDEX_PATH,
        metadata_path=settings.FAISS_METADATA_PATH
    )
    
    _index.create_index(index_type)
    _index.add_vectors(vectors, metadata)
    _index.save()
    
    return _index
