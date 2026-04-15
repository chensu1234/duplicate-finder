"""
基本扫描示例

演示如何使用 Duplicate Finder 扫描重复文件
"""

from dup_finder.scanner import FileScanner
from dup_finder.hasher import FileHasher
from dup_finder.comparator import FileComparator
from dup_finder.config import Config


def basic_scan(directory: str = '.'):
    """
    基本扫描示例
    
    Args:
        directory: 要扫描的目录
    """
    # 创建配置
    config = Config()
    
    # 创建文件扫描器
    scanner = FileScanner(config)
    print(f"扫描目录: {directory}")
    
    # 扫描文件
    files = scanner.scan(directory)
    print(f"找到 {len(files)} 个文件")
    
    # 计算哈希值
    hasher = FileHasher(config)
    print("计算哈希值...")
    file_hashes = hasher.compute_hashes(files)
    
    # 查找重复文件
    comparator = FileComparator(config)
    duplicates = comparator.find_duplicates(file_hashes)
    
    # 显示结果
    print(f"\n找到 {len(duplicates)} 组重复文件")
    
    for idx, group in enumerate(duplicates[:5], 1):
        print(f"\n重复组 #{idx}:")
        for filepath in group:
            size = FileScanner._check_file_size.__code__
            print(f"  - {filepath}")


if __name__ == '__main__':
    basic_scan()
