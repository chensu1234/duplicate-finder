"""文件清理器测试"""

import pytest
import tempfile
import os
from pathlib import Path

from dup_finder.cleaner import FileCleaner, CleanResult
from dup_finder.config import Config


@pytest.fixture
def test_directory():
    """创建测试目录和重复文件"""
    with tempfile.TemporaryDirectory() as tmpdir:
        test_dir = Path(tmpdir)
        
        # 创建重复文件
        file1 = test_dir / "original.txt"
        file2 = test_dir / "duplicate1.txt"
        file3 = test_dir / "duplicate2.txt"
        
        content = "Same content"
        file1.write_text(content)
        file2.write_text(content)
        file3.write_text(content)
        
        yield str(test_dir), [str(file1), str(file2), str(file3)]


@pytest.fixture
def config():
    """创建测试配置"""
    cfg = Config()
    cfg.set('dry_run', False)  # 禁用预览模式以便测试
    cfg.set('trash_enabled', False)  # 禁用回收站
    cfg.set('confirm_before_delete', False)
    return cfg


def test_cleaner_init(config):
    """测试清理器初始化"""
    cleaner = FileCleaner(config)
    
    assert cleaner.dry_run == False
    assert cleaner.trash_enabled == False


def test_cleaner_delete(test_directory, config):
    """测试直接删除"""
    test_dir, duplicates = test_directory
    
    cleaner = FileCleaner(config)
    deleted = cleaner.clean_delete([duplicates])
    
    # 应该删除 2 个文件（保留第一个）
    assert deleted == 2
    
    # 检查文件状态
    assert os.path.exists(duplicates[0])  # 原件保留
    assert not os.path.exists(duplicates[1])  # 重复文件被删除
    assert not os.path.exists(duplicates[2])  # 重复文件被删除


def test_cleaner_dry_run(test_directory, config):
    """测试预览模式"""
    config.set('dry_run', True)
    test_dir, duplicates = test_directory
    
    cleaner = FileCleaner(config)
    deleted = cleaner.clean_delete([duplicates])
    
    # 预览模式不应该删除任何文件
    assert deleted == 0
    
    # 所有文件都应该存在
    assert all(os.path.exists(f) for f in duplicates)


def test_cleaner_auto(test_directory, config):
    """测试自动清理"""
    test_dir, duplicates = test_directory
    
    cleaner = FileCleaner(config)
    cleaned = cleaner.clean_auto([duplicates])
    
    # 应该清理 2 个文件
    assert cleaned == 2
    
    # 只有原件存在
    assert os.path.exists(duplicates[0])
    assert not os.path.exists(duplicates[1])
    assert not os.path.exists(duplicates[2])


def test_cleaner_empty_list(config):
    """测试清理空列表"""
    cleaner = FileCleaner(config)
    
    deleted = cleaner.clean_delete([])
    assert deleted == 0
    
    cleaned = cleaner.clean_auto([])
    assert cleaned == 0


def test_format_size():
    """测试大小格式化"""
    from dup_finder.cleaner import FileCleaner
    
    cleaner = FileCleaner(Config())
    
    assert cleaner._format_size(100) == "100.0 B"
    assert cleaner._format_size(1024) == "1.0 KB"
    assert cleaner._format_size(1024 * 1024) == "1.0 MB"
    assert cleaner._format_size(1024 * 1024 * 1024) == "1.0 GB"


def test_safe_delete():
    """测试安全删除"""
    from dup_finder.cleaner import safe_delete
    
    with tempfile.TemporaryDirectory() as tmpdir:
        test_file = Path(tmpdir) / "test.txt"
        test_file.write_text("test")
        
        # 直接删除（不使用回收站）
        result = safe_delete(str(test_file), use_trash=False)
        assert result == True
        assert not test_file.exists()


def test_clean_result():
    """测试清理结果"""
    result = CleanResult(
        deleted=10,
        hardlinked=5,
        moved_to_trash=3,
        failed=2,
        space_freed=1024 * 1024
    )
    
    assert result.deleted == 10
    assert result.hardlinked == 5
    assert result.moved_to_trash == 3
    assert result.failed == 2
    assert result.space_freed == 1024 * 1024


def test_cleaner_with_single_file(config):
    """测试清理单个文件的组"""
    with tempfile.TemporaryDirectory() as tmpdir:
        test_file = Path(tmpdir) / "single.txt"
        test_file.write_text("content")
        
        cleaner = FileCleaner(config)
        deleted = cleaner.clean_delete([[str(test_file)]])
        
        # 单个文件的组不应该被删除
        assert deleted == 0
        assert test_file.exists()


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
