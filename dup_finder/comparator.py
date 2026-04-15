"""
文件比较模块

负责根据哈希值查找重复文件
"""

import os
from collections import defaultdict
from typing import List, Dict, Set, Tuple
from dataclasses import dataclass

from dup_finder.config import Config


@dataclass
class DuplicateGroup:
    """
    重复文件组数据类
    
    一组具有相同哈希值的文件
    """
    hash_value: str
    files: List[str]
    size: int
    
    @property
    def count(self) -> int:
        """返回组中文件数量"""
        return len(self.files)
    
    @property
    def total_size(self) -> int:
        """返回组中所有文件的总大小"""
        return self.size * self.count
    
    @property
    def recoverable_size(self) -> int:
        """返回可回收的空间大小（保留一个文件）"""
        return self.size * (self.count - 1)


class FileComparator:
    """
    文件比较器
    
    根据哈希值比较文件，找出重复文件
    """
    
    def __init__(self, config: Config):
        """
        初始化文件比较器

        Args:
            config: 配置对象
        """
        self.config = config
        self.compare_count = 0
    
    def find_duplicates(self, file_hashes: Dict[str, str]) -> List[List[str]]:
        """
        从文件哈希映射中查找重复文件

        Args:
            file_hashes: 文件路径到哈希值的映射

        Returns:
            重复文件组列表，每组是一个文件路径列表
        """
        # 按哈希值分组
        hash_groups = defaultdict(list)
        
        for filepath, hash_value in file_hashes.items():
            hash_groups[hash_value].append(filepath)
        
        # 找出有多个文件的组
        duplicates = []
        
        for hash_value, files in hash_groups.items():
            if len(files) > 1:
                # 按修改时间排序，最旧的在前
                sorted_files = sorted(files, key=lambda f: os.path.getmtime(f))
                duplicates.append(sorted_files)
                self.compare_count += len(files)
        
        # 按可回收空间排序（最大的在前）
        duplicates.sort(key=lambda group: self._group_size(group), reverse=True)
        
        return duplicates
    
    def find_duplicates_advanced(self, file_hashes: Dict[str, str],
                                 min_size: int = 0,
                                 max_count: int = -1) -> List[DuplicateGroup]:
        """
        高级重复文件查找，返回更详细的信息

        Args:
            file_hashes: 文件路径到哈希值的映射
            min_size: 最小文件大小限制（字节）
            max_count: 最大返回组数（-1 表示无限制）

        Returns:
            DuplicateGroup 对象列表
        """
        # 按哈希值分组
        hash_groups = defaultdict(list)
        
        for filepath, hash_value in file_hashes.items():
            hash_groups[hash_value].append(filepath)
        
        # 构建 DuplicateGroup
        duplicate_groups = []
        
        for hash_value, files in hash_groups.items():
            if len(files) > 1:
                # 获取文件大小
                try:
                    size = os.path.getsize(files[0])
                    
                    # 检查最小大小
                    if size < min_size:
                        continue
                    
                    # 按修改时间排序
                    sorted_files = sorted(files, key=lambda f: os.path.getmtime(f))
                    
                    group = DuplicateGroup(
                        hash_value=hash_value,
                        files=sorted_files,
                        size=size
                    )
                    
                    duplicate_groups.append(group)
                
                except OSError:
                    continue
        
        # 按可回收空间排序
        duplicate_groups.sort(
            key=lambda g: g.recoverable_size,
            reverse=True
        )
        
        # 限制返回数量
        if max_count > 0:
            duplicate_groups = duplicate_groups[:max_count]
        
        return duplicate_groups
    
    def _group_size(self, group: List[str]) -> int:
        """
        计算文件组的可回收空间

        Args:
            group: 文件路径列表

        Returns:
            可回收的字节数
        """
        if not group:
            return 0
        
        try:
            size = os.path.getsize(group[0])
            return size * (len(group) - 1)
        except OSError:
            return 0
    
    def get_duplicate_stats(self, duplicates: List[List[str]]) -> dict:
        """
        获取重复文件统计信息

        Args:
            duplicates: 重复文件组列表

        Returns:
            统计信息字典
        """
        total_groups = len(duplicates)
        total_files = sum(len(group) for group in duplicates)
        total_dupes = sum(len(group) - 1 for group in duplicates)
        recoverable = sum(self._group_size(group) for group in duplicates)
        
        return {
            'groups': total_groups,
            'total_files': total_files,
            'duplicate_files': total_dupes,
            'recoverable_size': recoverable,
        }
    
    def filter_by_path(self, duplicates: List[List[str]],
                      patterns: List[str]) -> List[List[str]]:
        """
        根据路径模式过滤重复文件组

        Args:
            duplicates: 重复文件组列表
            patterns: 路径模式列表（包含或排除）

        Returns:
            过滤后的重复文件组列表
        """
        filtered = []
        
        for group in duplicates:
            # 检查组中是否有文件匹配模式
            matching_files = [
                f for f in group
                if any(pattern in f for pattern in patterns)
            ]
            
            if matching_files:
                # 如果有匹配的文件，保留整个组
                # 或者只保留匹配的文件
                filtered.append(group)
        
        return filtered
    
    def sort_by_criteria(self, duplicates: List[List[str]],
                        criteria: str = 'size') -> List[List[str]]:
        """
        根据指定标准排序重复文件组

        Args:
            duplicates: 重复文件组列表
            criteria: 排序标准 ('size', 'count', 'path')

        Returns:
            排序后的重复文件组列表
        """
        if criteria == 'size':
            return sorted(duplicates, key=self._group_size, reverse=True)
        elif criteria == 'count':
            return sorted(duplicates, key=len, reverse=True)
        elif criteria == 'path':
            return sorted(duplicates, key=lambda g: g[0])
        else:
            return duplicates


def find_common_files(file_lists: List[List[str]],
                      file_hashes: Dict[str, str]) -> List[str]:
    """
    在多个文件列表中查找共同的重复文件

    用于比较多个目录之间的共同文件

    Args:
        file_lists: 多个文件列表
        file_hashes: 文件哈希映射

    Returns:
        共同的文件哈希值列表
    """
    if not file_lists:
        return []
    
    # 获取每个列表的哈希值集合
    hash_sets = []
    for file_list in file_lists:
        hash_set = set()
        for filepath in file_list:
            if filepath in file_hashes:
                hash_set.add(file_hashes[filepath])
        hash_sets.append(hash_set)
    
    # 找出所有集合的交集
    common_hashes = hash_sets[0]
    for hash_set in hash_sets[1:]:
        common_hashes = common_hashes.intersection(hash_set)
    
    return list(common_hashes)


def compare_directories(dir1: str, dir2: str,
                       file_hashes: Dict[str, str]) -> Tuple[int, int]:
    """
    比较两个目录的文件，返回统计信息

    Args:
        dir1: 第一个目录
        dir2: 第二个目录
        file_hashes: 文件哈希映射

    Returns:
        (共同文件数, 不同文件数)
    """
    import os
    from pathlib import Path
    
    dir1_files = []
    dir2_files = []
    
    for filepath, hash_value in file_hashes.items():
        abs_path = os.path.abspath(filepath)
        if abs_path.startswith(os.path.abspath(dir1)):
            dir1_files.append(hash_value)
        elif abs_path.startswith(os.path.abspath(dir2)):
            dir2_files.append(hash_value)
    
    set1 = set(dir1_files)
    set2 = set(dir2_files)
    
    common = len(set1.intersection(set2))
    different = len(set1.symmetric_difference(set2))
    
    return common, different
