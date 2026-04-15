"""
文件哈希计算模块

负责计算文件的哈希值，支持多线程和增量计算
"""

import hashlib
import os
from pathlib import Path
from typing import List, Dict, Optional
from concurrent.futures import ThreadPoolExecutor, as_completed
from tqdm import tqdm

from dup_finder.config import Config


class FileHasher:
    """
    文件哈希计算器

    支持多种哈希算法和多线程计算
    """
    
    def __init__(self, config: Config):
        """
        初始化哈希计算器

        Args:
            config: 配置对象
        """
        self.config = config
        self.hash_algorithm = config.get('hash_algorithm', 'md5')
        self.threads = config.get('threads', 4)
        self.chunk_size = config.get('chunk_size', 8192)
        self.hashed_count = 0
        self.failed_count = 0
    
    def compute_hashes(self, filepaths: List[str]) -> Dict[str, str]:
        """
        计算文件列表的哈希值

        Args:
            filepaths: 文件路径列表

        Returns:
            文件路径到哈希值的映射字典
        """
        file_hashes = {}
        
        # 使用进度条
        show_progress = not self.config.get('quiet', False)
        
        with ThreadPoolExecutor(max_workers=self.threads) as executor:
            # 提交所有任务
            future_to_path = {
                executor.submit(self._compute_single_hash, filepath): filepath
                for filepath in filepaths
            }
            
            # 使用 tqdm 显示进度
            if show_progress:
                pbar = tqdm(
                    total=len(filepaths),
                    desc="计算哈希",
                    unit="文件",
                    colour="cyan"
                )
            
            # 收集结果
            for future in as_completed(future_to_path):
                filepath = future_to_path[future]
                try:
                    hash_value = future.result()
                    if hash_value:
                        file_hashes[filepath] = hash_value
                        self.hashed_count += 1
                except Exception as e:
                    self.failed_count += 1
                    if self.config.get('verbose', False):
                        print(f"计算哈希失败 {filepath}: {e}")
                
                if show_progress:
                    pbar.update(1)
            
            if show_progress:
                pbar.close()
        
        return file_hashes
    
    def _compute_single_hash(self, filepath: str) -> Optional[str]:
        """
        计算单个文件的哈希值

        Args:
            filepath: 文件路径

        Returns:
            哈希值，失败返回 None
        """
        try:
            # 根据算法选择哈希函数
            if self.hash_algorithm == 'md5':
                hash_func = hashlib.md5
            elif self.hash_algorithm == 'sha1':
                hash_func = hashlib.sha1
            elif self.hash_algorithm == 'sha256':
                hash_func = hashlib.sha256
            else:
                raise ValueError(f"不支持的哈希算法: {self.hash_algorithm}")
            
            hasher = hash_func()
            
            # 增量读取文件
            with open(filepath, 'rb') as f:
                while chunk := f.read(self.chunk_size):
                    hasher.update(chunk)
            
            return hasher.hexdigest()
        
        except (IOError, OSError) as e:
            return None
    
    def compute_hash_quick(self, filepath: str, sample_size: int = 8192) -> Optional[str]:
        """
        快速计算文件哈希值（仅读取文件开头部分）

        用于初步筛选，避免计算完整哈希

        Args:
            filepath: 文件路径
            sample_size: 采样大小（字节）

        Returns:
            哈希值，失败返回 None
        """
        try:
            hash_func = hashlib.md5 if self.hash_algorithm == 'md5' else \
                        hashlib.sha1 if self.hash_algorithm == 'sha1' else \
                        hashlib.sha256
            
            hasher = hash_func()
            
            with open(filepath, 'rb') as f:
                chunk = f.read(sample_size)
                hasher.update(chunk)
            
            return hasher.hexdigest()
        
        except (IOError, OSError):
            return None
    
    def verify_hash(self, filepath: str, expected_hash: str) -> bool:
        """
        验证文件的哈希值

        Args:
            filepath: 文件路径
            expected_hash: 期望的哈希值

        Returns:
            True 如果哈希值匹配
        """
        actual_hash = self._compute_single_hash(filepath)
        return actual_hash == expected_hash
    
    def get_hash_stats(self) -> dict:
        """
        获取哈希计算统计信息

        Returns:
            包含统计信息的字典
        """
        return {
            'hashed': self.hashed_count,
            'failed': self.failed_count,
            'total': self.hashed_count + self.failed_count,
        }


def compare_files_by_size(filepaths: List[str]) -> Dict[int, List[str]]:
    """
    按文件大小分组

    用于初步筛选，只有大小相同的文件才可能重复

    Args:
        filepaths: 文件路径列表

    Returns:
        文件大小到文件列表的映射
    """
    size_groups = {}
    
    for filepath in filepaths:
        try:
            size = os.path.getsize(filepath)
            if size not in size_groups:
                size_groups[size] = []
            size_groups[size].append(filepath)
        except OSError:
            continue
    
    # 只返回有多个文件的组
    return {size: files for size, files in size_groups.items() if len(files) > 1}


def compute_file_hash_chunk(filepath: str, start: int, size: int,
                            algorithm: str = 'md5') -> Optional[str]:
    """
    计算文件特定块的哈希值

    用于大文件的并行哈希计算

    Args:
        filepath: 文件路径
        start: 起始偏移量
        size: 块大小
        algorithm: 哈希算法

    Returns:
        哈希值，失败返回 None
    """
    try:
        if algorithm == 'md5':
            hash_func = hashlib.md5
        elif algorithm == 'sha1':
            hash_func = hashlib.sha1
        elif algorithm == 'sha256':
            hash_func = hashlib.sha256
        else:
            return None
        
        hasher = hash_func()
        
        with open(filepath, 'rb') as f:
            f.seek(start)
            chunk = f.read(size)
            hasher.update(chunk)
        
        return hasher.hexdigest()
    
    except (IOError, OSError):
        return None
