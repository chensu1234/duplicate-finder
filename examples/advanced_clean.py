"""
高级清理示例

演示如何使用 Duplicate Finder 进行高级清理操作
"""

from dup_finder.scanner import FileScanner
from dup_finder.hasher import FileHasher
from dup_finder.comparator import FileComparator
from dup_finder.cleaner import FileCleaner
from dup_finder.reporter import ReportGenerator
from dup_finder.config import Config
import os


def advanced_clean(directory: str = '.'):
    """
    高级清理示例
    
    Args:
        directory: 要清理的目录
    """
    # 创建自定义配置
    config = Config()
    config.update({
        'hash_algorithm': 'sha256',  # 使用更安全的 SHA256
        'min_size': 1024,  # 只处理大于 1KB 的文件
        'exclude_patterns': ['.git/*', 'node_modules/*', '*.log'],
        'threads': 8,  # 使用更多线程
        'dry_run': False,  # 实际删除文件
        'trash_enabled': True,  # 使用回收站
    })
    
    # 扫描和查找重复
    scanner = FileScanner(config)
    files = scanner.scan(directory)
    print(f"扫描完成: {len(files)} 个文件")
    
    hasher = FileHasher(config)
    file_hashes = hasher.compute_hashes(files)
    
    comparator = FileComparator(config)
    duplicates = comparator.find_duplicates(file_hashes)
    
    # 统计信息
    stats = comparator.get_duplicate_stats(duplicates)
    print(f"\n统计:")
    print(f"  重复组: {stats['groups']}")
    print(f"  重复文件: {stats['duplicate_files']}")
    print(f"  可释放空间: {format_size(stats['recoverable_size'])}")
    
    # 生成报告
    reporter = ReportGenerator(config)
    report_path = 'duplicate_report.html'
    reporter.generate_report(duplicates, report_path, 'html')
    print(f"\n报告已生成: {report_path}")
    
    # 清理
    cleaner = FileCleaner(config)
    
    # 交互式清理
    print("\n开始交互式清理...")
    cleaned = cleaner.clean_interactive(duplicates)
    print(f"清理完成: {cleaned} 个文件")
    
    # 或者自动清理
    # cleaned = cleaner.clean_auto(duplicates)
    # print(f"自动清理完成: {cleaned} 个文件")


def format_size(size_bytes: int) -> str:
    """格式化文件大小"""
    for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
        if size_bytes < 1024.0:
            return f"{size_bytes:.1f} {unit}"
        size_bytes /= 1024.0
    return f"{size_bytes:.1f} PB"


def scan_with_filters(directory: str = '.'):
    """
    使用过滤器扫描
    
    Args:
        directory: 要扫描的目录
    """
    config = Config()
    
    # 配置过滤器
    config.update({
        'include_patterns': ['*.jpg', '*.png', '*.gif'],  # 只扫描图像
        'min_size': 100 * 1024,  # 大于 100KB
        'max_size': 10 * 1024 * 1024,  # 小于 10MB
        'max_depth': 3,  # 最多 3 层深度
    })
    
    scanner = FileScanner(config)
    files = scanner.scan(directory)
    
    print(f"找到 {len(files)} 个符合条件的文件")
    
    # 显示前 10 个文件
    for filepath in files[:10]:
        size = os.path.getsize(filepath)
        print(f"  {filepath} ({format_size(size)})")


def compare_directories(dir1: str, dir2: str):
    """
    比较两个目录
    
    Args:
        dir1: 第一个目录
        dir2: 第二个目录
    """
    from dup_finder.comparator import compare_directories
    
    config = Config()
    
    # 扫描两个目录
    scanner = FileScanner(config)
    
    files1 = scanner.scan(dir1)
    files2 = scanner.scan(dir2)
    
    # 计算哈希
    hasher = FileHasher(config)
    hashes1 = hasher.compute_hashes(files1)
    hashes2 = hasher.compute_hashes(files2)
    
    # 合并哈希
    all_hashes = {**hashes1, **hashes2}
    
    # 比较
    common, different = compare_directories(dir1, dir2, all_hashes)
    
    print(f"共同文件: {common}")
    print(f"不同文件: {different}")


if __name__ == '__main__':
    import sys
    
    if len(sys.argv) > 1:
        directory = sys.argv[1]
    else:
        directory = '.'
    
    print("选择操作:")
    print("1. 高级清理")
    print("2. 使用过滤器扫描")
    print("3. 比较两个目录")
    
    choice = input("请选择 (1-3): ")
    
    if choice == '1':
        advanced_clean(directory)
    elif choice == '2':
        scan_with_filters(directory)
    elif choice == '3':
        if len(sys.argv) > 2:
            compare_directories(sys.argv[1], sys.argv[2])
        else:
            print("请提供两个目录路径")
    else:
        print("无效选择")
