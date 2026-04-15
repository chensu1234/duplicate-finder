"""
文件扫描器模块

负责递归扫描目录，收集文件信息
"""

import os
import fnmatch
from pathlib import Path
from typing import List, Set, Optional
from datetime import datetime
from dataclasses import dataclass

from dup_finder.config import Config


@dataclass
class FileInfo:
    """文件信息数据类"""
    path: str
    size: int
    mtime: float
    hash_value: Optional[str] = None
    
    def __hash__(self):
        return hash(self.path)


class FileScanner:
    """
    文件扫描器

    递归扫描指定目录，收集符合条件的文件信息
    """
    
    def __init__(self, config: Config):
        """
        初始化文件扫描器

        Args:
            config: 配置对象
        """
        self.config = config
        self.scanned_count = 0
        self.skipped_count = 0
    
    def scan(self, directory: str) -> List[str]:
        """
        扫描目录，返回符合条件的文件路径列表

        Args:
            directory: 要扫描的目录路径

        Returns:
            文件路径列表
        """
        directory = Path(directory).resolve()
        
        if not directory.exists():
            raise FileNotFoundError(f"目录不存在: {directory}")
        
        if not directory.is_dir():
            raise NotADirectoryError(f"不是目录: {directory}")
        
        files = []
        
        # 使用 os.walk 遍历目录
        for root, dirs, filenames in os.walk(directory):
            root_path = Path(root)
            
            # 检查最大深度
            max_depth = self.config.get('max_depth', -1)
            if max_depth >= 0:
                depth = len(root_path.relative_to(directory).parts)
                if depth > max_depth:
                    # 清空子目录，不再继续深入
                    dirs[:] = []
                    continue
            
            # 过滤隐藏目录
            if not self.config.get('include_hidden', False):
                dirs[:] = [d for d in dirs if not d.startswith('.')]
            
            # 排除特定目录
            exclude_patterns = self.config.get('exclude_patterns', [])
            if exclude_patterns:
                dirs[:] = [
                    d for d in dirs
                    if not any(fnmatch.fnmatch(d, pattern.strip())
                              for pattern in exclude_patterns)
                ]
            
            # 处理文件
            for filename in filenames:
                filepath = root_path / filename
                
                # 检查文件是否应该被包含
                if not self._should_include_file(filepath):
                    self.skipped_count += 1
                    continue
                
                # 检查文件大小
                if not self._check_file_size(filepath):
                    self.skipped_count += 1
                    continue
                
                files.append(str(filepath))
                self.scanned_count += 1
        
        return files
    
    def _should_include_file(self, filepath: Path) -> bool:
        """
        检查文件是否应该被包含在扫描中

        Args:
            filepath: 文件路径

        Returns:
            True 如果应该包含，False 否则
        """
        # 跳过隐藏文件
        if not self.config.get('include_hidden', False):
            if filepath.name.startswith('.'):
                return False
        
        # 跳过符号链接（如果不跟随）
        if not self.config.get('follow_symlinks', False):
            if filepath.is_symlink():
                return False
        
        # 检查包含模式
        include_patterns = self.config.get('include_patterns', [])
        if include_patterns:
            if not any(fnmatch.fnmatch(filepath.name, pattern.strip())
                      for pattern in include_patterns):
                return False
        
        # 检查排除模式
        exclude_patterns = self.config.get('exclude_patterns', [])
        if exclude_patterns:
            # 检查文件名
            if any(fnmatch.fnmatch(filepath.name, pattern.strip())
                   for pattern in exclude_patterns):
                return False
            
            # 检查相对路径
            try:
                rel_path = str(filepath)
                if any(fnmatch.fnmatch(rel_path, pattern.strip())
                      for pattern in exclude_patterns):
                    return False
            except (ValueError, TypeError):
                pass
        
        return True
    
    def _check_file_size(self, filepath: Path) -> bool:
        """
        检查文件大小是否符合要求

        Args:
            filepath: 文件路径

        Returns:
            True 如果符合要求，False 否则
        """
        try:
            size = filepath.stat().st_size
        except OSError:
            return False
        
        min_size = self.config.get('min_size', 0)
        max_size = self.config.get('max_size', -1)
        
        if min_size > 0 and size < min_size:
            return False
        
        if max_size > 0 and size > max_size:
            return False
        
        return True
    
    def get_scan_stats(self) -> dict:
        """
        获取扫描统计信息

        Returns:
            包含扫描统计信息的字典
        """
        return {
            'scanned': self.scanned_count,
            'skipped': self.skipped_count,
            'total': self.scanned_count + self.skipped_count,
        }
    
    def get_file_info(self, filepath: str) -> FileInfo:
        """
        获取文件的详细信息

        Args:
            filepath: 文件路径

        Returns:
            FileInfo 对象
        """
        path = Path(filepath)
        stat = path.stat()
        
        return FileInfo(
            path=str(path.resolve()),
            size=stat.st_size,
            mtime=stat.st_mtime,
        )


def is_image_file(filepath: Path) -> bool:
    """
    检查是否是图像文件

    Args:
        filepath: 文件路径

    Returns:
        True 如果是图像文件
    """
    image_extensions = {'.jpg', '.jpeg', '.png', '.gif', '.bmp', '.tiff', '.webp'}
    return filepath.suffix.lower() in image_extensions


def is_video_file(filepath: Path) -> bool:
    """
    检查是否是视频文件

    Args:
        filepath: 文件路径

    Returns:
        True 如果是视频文件
    """
    video_extensions = {'.mp4', '.avi', '.mov', '.wmv', '.flv', '.mkv', '.webm'}
    return filepath.suffix.lower() in video_extensions


def is_audio_file(filepath: Path) -> bool:
    """
    检查是否是音频文件

    Args:
        filepath: 文件路径

    Returns:
        True 如果是音频文件
    """
    audio_extensions = {'.mp3', '.wav', '.flac', '.aac', '.ogg', '.m4a'}
    return filepath.suffix.lower() in audio_extensions
