"""哈希计算器测试"""

import pytest
import tempfile
from pathlib import Path

from dup_finder.hasher import FileHasher
from dup_finder.config import Config


@pytest.fixture
def test_files():
    """创建测试文件"""
    with tempfile.TemporaryDirectory() as tmpdir:
        test_dir = Path(tmpdir)
        
        # 创建相同的文件
        file1 = test_dir / "same1.txt"
        file2 = test_dir / "same2.txt"
        content = "Hello, World!"
        file1.write_text(content)
        file2.write_text(content)
        
        # 创建不同的文件
        file3 = test_dir / "different.txt"
        file3.write_text("Different content")
        
        yield [str(file1), str(file2), str(file3)]


@pytest.fixture
def config():
    """创建测试配置"""
    return Config()


def test_hasher_md5(test_files, config):
    """测试 MD5 哈希计算"""
    config.set('hash_algorithm', 'md5')
    config.set('quiet', True)
    
    hasher = FileHasher(config)
    hashes = hasher.compute_hashes(test_files)
    
    # 相同的文件应该有相同的哈希值
    assert hashes[test_files[0]] == hashes[test_files[1]]
    # 不同的文件应该有不同的哈希值
    assert hashes[test_files[0]] != hashes[test_files[2]]


def test_hasher_sha1(test_files, config):
    """测试 SHA1 哈希计算"""
    config.set('hash_algorithm', 'sha1')
    config.set('quiet', True)
    
    hasher = FileHasher(config)
    hashes = hasher.compute_hashes(test_files)
    
    assert len(hashes) == len(test_files)


def test_hasher_sha256(test_files, config):
    """测试 SHA256 哈希计算"""
    config.set('hash_algorithm', 'sha256')
    config.set('quiet', True)
    
    hasher = FileHasher(config)
    hashes = hasher.compute_hashes(test_files)
    
    assert len(hashes) == len(test_files)


def test_hasher_quick(test_files, config):
    """测试快速哈希计算"""
    hasher = FileHasher(config)
    
    hash1 = hasher.compute_hash_quick(test_files[0])
    hash2 = hasher.compute_hash_quick(test_files[1])
    
    # 相同的文件应该有相同的快速哈希值
    assert hash1 == hash2


def test_hasher_verify(test_files, config):
    """测试哈希验证"""
    hasher = FileHasher(config)
    
    # 计算第一个文件的哈希
    expected_hash = hasher.compute_hash_quick(test_files[0])
    
    # 验证应该成功
    assert hasher.verify_hash(test_files[0], expected_hash)
    
    # 验证错误的哈希应该失败
    assert not hasher.verify_hash(test_files[0], "wrong_hash")


def test_hasher_stats(test_files, config):
    """测试哈希统计"""
    config.set('quiet', True)
    
    hasher = FileHasher(config)
    hasher.compute_hashes(test_files)
    stats = hasher.get_hash_stats()
    
    assert stats['hashed'] == len(test_files)
    assert stats['failed'] == 0


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
