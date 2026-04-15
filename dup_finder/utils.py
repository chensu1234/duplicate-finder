"""
工具函数模块

提供各种辅助函数
"""

import os
import sys
import hashlib
from pathlib import Path
from typing import List, Optional, Set
from datetime import datetime


def format_size(size_bytes: int) -> str:
    """
    格式化文件大小为人类可读格式

    Args:
        size_bytes: 字节数

    Returns:
        格式化后的大小字符串
    """
    for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
        if size_bytes < 1024.0:
            return f"{size_bytes:.1f} {unit}"
        size_bytes /= 1024.0
    return f"{size_bytes:.1f} PB"


def parse_size(size_str: str) -> int:
    """
    解析大小字符串为字节数

    支持: K, M, G, T 后缀（不区分大小写）

    Args:
        size_str: 大小字符串，如 "1M", "100K", "2G"

    Returns:
        字节数
    """
    size_str = size_str.strip().upper()
    
    if size_str == '-1':
        return -1
    
    multipliers = {
        'K': 1024,
        'M': 1024 ** 2,
        'G': 1024 ** 3,
        'T': 1024 ** 4,
    }
    
    for suffix, mult in multipliers.items():
        if size_str.endswith(suffix):
            return int(size_str[:-1]) * mult
    
    return int(size_str)


def get_file_hash(filepath: str, algorithm: str = 'md5',
                  sample_size: Optional[int] = None) -> Optional[str]:
    """
    计算文件的哈希值

    Args:
        filepath: 文件路径
        algorithm: 哈希算法 ('md5', 'sha1', 'sha256')
        sample_size: 采样大小（None 表示完整计算）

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
            if sample_size is None:
                # 完整计算
                while chunk := f.read(8192):
                    hasher.update(chunk)
            else:
                # 采样计算
                chunk = f.read(sample_size)
                hasher.update(chunk)
        
        return hasher.hexdigest()
    
    except (IOError, OSError):
        return None


def are_files_equal(filepath1: str, filepath2: str,
                     quick_check: bool = True) -> bool:
    """
    比较两个文件是否相同

    Args:
        filepath1: 第一个文件路径
        filepath2: 第二个文件路径
        quick_check: 是否进行快速检查（先比较大小）

    Returns:
        True 如果文件相同
    """
    try:
        # 快速检查：比较大小
        if quick_check:
            size1 = os.path.getsize(filepath1)
            size2 = os.path.getsize(filepath2)
            if size1 != size2:
                return False
        
        # 比较哈希
        hash1 = get_file_hash(filepath1)
        hash2 = get_file_hash(filepath2)
        
        return hash1 == hash2
    
    except (IOError, OSError):
        return False


def filter_files_by_pattern(filepaths: List[str],
                            patterns: List[str],
                            include: bool = True) -> List[str]:
    """
    根据文件名模式过滤文件列表

    Args:
        filepaths: 文件路径列表
        patterns: 文件名模式列表（支持通配符）
        include: True 包含匹配的文件，False 排除匹配的文件

    Returns:
        过滤后的文件列表
    """
    import fnmatch
    
    if not patterns:
        return filepaths
    
    filtered = []
    
    for filepath in filepaths:
        filename = os.path.basename(filepath)
        matches = any(fnmatch.fnmatch(filename, pattern) for pattern in patterns)
        
        if include and matches:
            filtered.append(filepath)
        elif not include and not matches:
            filtered.append(filepath)
    
    return filtered


def filter_files_by_size(filepaths: List[str],
                         min_size: int = 0,
                         max_size: int = -1) -> List[str]:
    """
    根据文件大小过滤文件列表

    Args:
        filepaths: 文件路径列表
        min_size: 最小文件大小（字节）
        max_size: 最大文件大小（字节，-1 表示无限制）

    Returns:
        过滤后的文件列表
    """
    filtered = []
    
    for filepath in filepaths:
        try:
            size = os.path.getsize(filepath)
            
            if min_size > 0 and size < min_size:
                continue
            
            if max_size > 0 and size > max_size:
                continue
            
            filtered.append(filepath)
        
        except OSError:
            continue
    
    return filtered


def get_unique_files(filepaths: List[str]) -> Set[str]:
    """
    去重文件列表（基于路径）

    Args:
        filepaths: 文件路径列表

    Returns:
        去重后的文件集合
    """
    return set(os.path.abspath(filepath) for filepath in filepaths)


def split_into_chunks(items: List, chunk_size: int) -> List[List]:
    """
    将列表分割成指定大小的块

    Args:
        items: 原始列表
        chunk_size: 块大小

    Returns:
        分割后的列表列表
    """
    return [
        items[i:i + chunk_size]
        for i in range(0, len(items), chunk_size)
    ]


def safe_filename(filename: str) -> str:
    """
    将文件名转换为安全格式（移除危险字符）

    Args:
        filename: 原始文件名

    Returns:
        安全的文件名
    """
    import re
    
    # 移除危险字符
    safe = re.sub(r'[<>:"/\\|?*]', '', filename)
    
    # 限制长度
    if len(safe) > 255:
        safe = safe[:255]
    
    return safe or 'unnamed'


def get_temp_directory() -> Path:
    """
    获取临时目录路径

    Returns:
        临时目录路径
    """
    import tempfile
    
    temp_dir = Path(tempfile.gettempdir()) / 'duplicate-finder'
    temp_dir.mkdir(exist_ok=True)
    return temp_dir


def ensure_directory(directory: str) -> Path:
    """
    确保目录存在，不存在则创建

    Args:
        directory: 目录路径

    Returns:
        目录路径对象
    """
    dir_path = Path(directory)
    dir_path.mkdir(parents=True, exist_ok=True)
    return dir_path


def format_timestamp(timestamp: float) -> str:
    """
    格式化时间戳为可读字符串

    Args:
        timestamp: Unix 时间戳

    Returns:
        格式化后的时间字符串
    """
    dt = datetime.fromtimestamp(timestamp)
    return dt.strftime('%Y-%m-%d %H:%M:%S')


def format_duration(seconds: float) -> str:
    """
    格式化持续时间为可读字符串

    Args:
        seconds: 秒数

    Returns:
        格式化后的持续时间字符串
    """
    if seconds < 1:
        return f"{seconds * 1000:.0f}ms"
    elif seconds < 60:
        return f"{seconds:.1f}s"
    elif seconds < 3600:
        minutes = int(seconds // 60)
        secs = int(seconds % 60)
        return f"{minutes}m {secs}s"
    else:
        hours = int(seconds // 3600)
        mins = int((seconds % 3600) // 60)
        return f"{hours}h {mins}m"


def is_executable(filepath: str) -> bool:
    """
    检查文件是否可执行

    Args:
        filepath: 文件路径

    Returns:
        True 如果可执行
    """
    return os.path.isfile(filepath) and os.access(filepath, os.X_OK)


def which(program: str) -> Optional[str]:
    """
    查找可执行文件的路径（类似 Unix 的 which 命令）

    Args:
        program: 程序名称

    Returns:
        程序路径，找不到返回 None
    """
    def is_exe(fpath):
        return os.path.isfile(fpath) and os.access(fpath, os.X_OK)
    
    fpath, _ = os.path.split(program)
    if fpath:
        if is_exe(program):
            return program
    else:
        for path in os.environ["PATH"].split(os.pathsep):
            exe_file = os.path.join(path, program)
            if is_exe(exe_file):
                return exe_file
    
    return None


def human_readable_number(number: int) -> str:
    """
    将数字转换为人类可读格式（如 1.2K, 3.4M）

    Args:
        number: 数字

    Returns:
        格式化后的字符串
    """
    for unit in ['', 'K', 'M', 'G', 'T']:
        if number < 1000:
            return f"{number:.1f}{unit}"
        number /= 1000
    return f"{number:.1f}P"


def get_disk_usage(path: str) -> dict:
    """
    获取磁盘使用情况

    Args:
        path: 路径

    Returns:
        包含磁盘使用信息的字典
    """
    usage = os.path.disk_usage(path)
    
    return {
        'total': usage.total,
        'used': usage.used,
        'free': usage.free,
        'percent': (usage.used / usage.total) * 100,
    }


def print_progress(current: int, total: int, prefix: str = ""):
    """
    打印进度条

    Args:
        current: 当前进度
        total: 总数
        prefix: 前缀文本
    """
    percent = (current / total) * 100 if total > 0 else 0
    bar_length = 50
    filled = int(bar_length * percent / 100)
    
    bar = '█' * filled + '░' * (bar_length - filled)
    
    sys.stdout.write(f"\r{prefix} [{bar}] {percent:.1f}% ({current}/{total})")
    sys.stdout.flush()
    
    if current >= total:
        sys.stdout.write('\n')


def clear_line():
    """清除当前行"""
    sys.stdout.write('\r\033[K')
    sys.stdout.flush()
