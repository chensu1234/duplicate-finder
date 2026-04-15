"""文件扫描器测试"""

import pytest
import os
import tempfile
from pathlib import Path

from dup_finder.scanner import FileScanner
from dup_finder.config import Config


@pytest.fixture
def test_directory():
    """创建测试目录"""
    with tempfile.TemporaryDirectory() as tmpdir:
        # 创建一些测试文件
        test_dir = Path(tmpdir)
        
        # 创建不同大小的文件
        (test_dir / "file1.txt").write_text("Hello")
        (test_dir / "file2.txt").write_text("World")
        (test_dir / "file3.txt").write_text("Hello")  # file1 的重复
        
        # 创建子目录
        subdir = test_dir / "subdir"
        subdir.mkdir()
        (subdir / "file4.txt").write_text("World")  # file2 的重复
        
        yield str(test_dir)


@pytest.fixture
def config():
    """创建测试配置"""
    return Config()


def test_scanner_basic(test_directory, config):
    """测试基本扫描功能"""
    scanner = FileScanner(config)
    files = scanner.scan(test_directory)
    
    assert len(files) == 4
    assert all(Path(f).exists() for f in files)


def test_scanner_with_size_filter(test_directory, config):
    """测试大小过滤"""
    config.set('min_size', 10)
    scanner = FileScanner(config)
    files = scanner.scan(test_directory)
    
    # 所有文件大小都小于 10 字节
    assert len(files) == 0


def test_scanner_with_pattern_filter(test_directory, config):
    """测试模式过滤"""
    config.set('include_patterns', ['*.txt'])
    scanner = FileScanner(config)
    files = scanner.scan(test_directory)
    
    # 应该找到所有 .txt 文件
    assert all(f.endswith('.txt') for f in files)


def test_scanner_excludes_hidden(test_directory, config):
    """测试排除隐藏文件"""
    # 创建隐藏文件
    hidden_file = Path(test_directory) / ".hidden"
    hidden_file.write_text("secret")
    
    scanner = FileScanner(config)
    files = scanner.scan(test_directory)
    
    # 不应该包含隐藏文件
    assert not any('.hidden' in f for f in files)


def test_scanner_stats(test_directory, config):
    """测试扫描统计"""
    scanner = FileScanner(config)
    files = scanner.scan(test_directory)
    stats = scanner.get_scan_stats()
    
    assert stats['scanned'] == len(files)
    assert stats['skipped'] >= 0


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
