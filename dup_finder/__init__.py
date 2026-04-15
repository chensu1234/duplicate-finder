"""
Duplicate Finder - 高效的文件去重和清理工具

一个快速、准确的文件去重工具，支持多种哈希算法、
交互式删除和硬链接功能。
"""

__version__ = "1.0.0"
__author__ = "Your Name"
__email__ = "your.email@example.com"

from dup_finder.scanner import FileScanner
from dup_finder.hasher import FileHasher
from dup_finder.comparator import FileComparator
from dup_finder.cleaner import FileCleaner
from dup_finder.reporter import ReportGenerator
from dup_finder.config import Config

__all__ = [
    "__version__",
    "__author__",
    "__email__",
    "FileScanner",
    "FileHasher",
    "FileComparator",
    "FileCleaner",
    "ReportGenerator",
    "Config",
]
