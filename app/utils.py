"""
Utility functions
"""
import os
import numpy as np
import uuid
from pathlib import Path
from typing import List, Tuple
import torch


def ensure_vector_db_exists(vector_db_path: str):
    """Tạo folder __vector_db nếu chưa tồn tại"""
    Path(vector_db_path).mkdir(parents=True, exist_ok=True)


def generate_vector_filename(user_id: str, image_id: str) -> str:
    """
    Tạo tên file theo format: userid_imageid_uuid.npy
    
    Args:
        user_id: User ID
        image_id: Image ID
        
    Returns:
        str: Filename (không bao gồm path)
    """
    unique_id = str(uuid.uuid4())
    return f"{user_id}_{image_id}_{unique_id}.npy"


def save_vector(vector: torch.Tensor, filepath: str):
    """
    Lưu vector vào file .npy
    
    Args:
        vector: Torch tensor
        filepath: Đường dẫn đầy đủ đến file
    """
    np_vector = vector.numpy().flatten()
    np.save(filepath, np_vector)


def load_vector(filepath: str) -> np.ndarray:
    """
    Load vector từ file .npy
    
    Args:
        filepath: Đường dẫn đầy đủ đến file
        
    Returns:
        np.ndarray: Vector
    """
    return np.load(filepath)


def get_user_vectors(vector_db_path: str, user_id: str) -> List[Tuple[str, np.ndarray]]:
    """
    Lấy tất cả vectors của một user
    
    Args:
        vector_db_path: Path đến thư mục __vector_db
        user_id: User ID
        
    Returns:
        List[Tuple[str, np.ndarray]]: List of (filename, vector)
    """
    vector_db = Path(vector_db_path)
    user_vectors = []
    
    # Duyệt qua tất cả file .npy có prefix là user_id
    pattern = f"{user_id}_*.npy"
    for filepath in vector_db.glob(pattern):
        vector = load_vector(str(filepath))
        user_vectors.append((filepath.name, vector))
    
    return user_vectors


def cosine_similarity(vec1: np.ndarray, vec2: np.ndarray) -> float:
    """
    Tính cosine similarity giữa 2 vectors
    
    Args:
        vec1: Vector thứ nhất
        vec2: Vector thứ hai
        
    Returns:
        float: Cosine similarity score (0-1)
    """
    # Nếu vectors đã được normalize, chỉ cần dot product
    return float(np.dot(vec1, vec2))


def search_similar_vectors(
    query_vector: np.ndarray, 
    user_vectors: List[Tuple[str, np.ndarray]], 
    top_k: int
) -> List[Tuple[str, float]]:
    """
    Tìm top K vectors tương đồng nhất
    
    Args:
        query_vector: Query vector
        user_vectors: List of (filename, vector)
        top_k: Number of results to return
        
    Returns:
        List[Tuple[str, float]]: List of (filename, similarity_score) sorted by score
    """
    if not user_vectors:
        return []
    
    # Tính similarity cho tất cả vectors
    similarities = []
    for filename, vector in user_vectors:
        score = cosine_similarity(query_vector, vector)
        similarities.append((filename, score))
    
    # Sắp xếp theo score giảm dần
    similarities.sort(key=lambda x: x[1], reverse=True)
    
    # Trả về top K
    return similarities[:top_k]


def parse_filename(filename: str) -> dict:
    """
    Parse filename để lấy thông tin
    Format: userid_imageid_uuid.npy
    
    Args:
        filename: Tên file
        
    Returns:
        dict: {"user_id": ..., "image_id": ..., "uuid": ...}
    """
    name_without_ext = filename.replace('.npy', '')
    parts = name_without_ext.split('_')
    
    if len(parts) >= 3:
        return {
            "user_id": parts[0],
            "image_id": parts[1],
            "uuid": '_'.join(parts[2:])  # UUID có thể chứa dấu gạch dưới
        }
    return {}

