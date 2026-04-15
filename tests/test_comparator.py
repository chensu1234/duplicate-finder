"""文件比较器测试"""

import pytest

from dup_finder.comparator import FileComparator, find_common_files
from dup_finder.config import Config


@pytest.fixture
def config():
    """创建测试配置"""
    return Config()


@pytest.fixture
def file_hashes():
    """创建测试文件哈希映射"""
    return {
        '/path/to/file1.txt': 'hash1',
        '/path/to/file2.txt': 'hash1',  # 与 file1 相同
        '/path/to/file3.txt': 'hash2',
        '/path/to/file4.txt': 'hash2',  # 与 file3 相同
        '/path/to/file5.txt': 'hash2',  # 与 file3 相同
        '/path/to/file6.txt': 'hash3',  # 唯一
    }


def test_find_duplicates_basic(config, file_hashes):
    """测试基本重复文件查找"""
    comparator = FileComparator(config)
    duplicates = comparator.find_duplicates(file_hashes)
    
    # 应该找到 2 组重复文件
    assert len(duplicates) == 2
    
    # 第一组：hash1 (2 个文件)
    assert len(duplicates[0]) == 2
    assert 'hash1' in str(duplicates[0])
    
    # 第二组：hash2 (3 个文件)
    assert len(duplicates[1]) == 3


def test_find_duplicates_no_duplicates(config):
    """测试无重复文件的情况"""
    file_hashes = {
        '/path/to/file1.txt': 'hash1',
        '/path/to/file2.txt': 'hash2',
        '/path/to/file3.txt': 'hash3',
    }
    
    comparator = FileComparator(config)
    duplicates = comparator.find_duplicates(file_hashes)
    
    assert len(duplicates) == 0


def test_find_duplicates_stats(config, file_hashes):
    """测试重复文件统计"""
    comparator = FileComparator(config)
    duplicates = comparator.find_duplicates(file_hashes)
    stats = comparator.get_duplicate_stats(duplicates)
    
    assert stats['groups'] == 2
    assert stats['total_files'] == 5
    assert stats['duplicate_files'] == 3


def test_find_duplicates_advanced(config, file_hashes):
    """测试高级重复文件查找"""
    comparator = FileComparator(config)
    groups = comparator.find_duplicates_advanced(file_hashes)
    
    assert len(groups) == 2
    
    # 检查第一个组
    assert groups[0].count == 3  # hash2 有 3 个文件
    assert groups[0].recoverable_size > 0
    
    # 检查排序（应该按可回收空间降序）
    assert groups[0].recoverable_size >= groups[1].recoverable_size


def test_filter_by_path(config, file_hashes):
    """测试路径过滤"""
    comparator = FileComparator(config)
    duplicates = comparator.find_duplicates(file_hashes)
    
    # 过滤包含 'file1' 的组
    filtered = comparator.filter_by_path(duplicates, ['file1'])
    
    assert len(filtered) >= 1


def test_sort_by_criteria(config, file_hashes):
    """测试按标准排序"""
    comparator = FileComparator(config)
    duplicates = comparator.find_duplicates(file_hashes)
    
    # 按大小排序
    sorted_by_size = comparator.sort_by_criteria(duplicates, 'size')
    assert sorted_by_size == duplicates  # 默认已按大小排序
    
    # 按数量排序
    sorted_by_count = comparator.sort_by_criteria(duplicates, 'count')
    assert len(sorted_by_count) == 2
    
    # 按路径排序
    sorted_by_path = comparator.sort_by_criteria(duplicates, 'path')
    assert len(sorted_by_path) == 2


def test_find_common_files():
    """测试查找共同文件"""
    file_hashes = {
        '/dir1/file1.txt': 'hash1',
        '/dir1/file2.txt': 'hash2',
        '/dir2/file1.txt': 'hash1',  # 与 dir1 相同
        '/dir2/file3.txt': 'hash3',
    }
    
    file_list1 = ['/dir1/file1.txt', '/dir1/file2.txt']
    file_list2 = ['/dir2/file1.txt', '/dir2/file3.txt']
    
    common = find_common_files([file_list1, file_list2], file_hashes)
    
    # 应该找到一个共同文件 (hash1)
    assert len(common) == 1
    assert 'hash1' in common


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
