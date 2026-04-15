"""
配置管理模块

负责加载、保存和管理配置
"""

import os
import yaml
from pathlib import Path
from typing import Dict, Any, Optional
from dataclasses import dataclass, field


@dataclass
class Config:
    """
    配置管理类
    
    支持从文件加载配置、命令行参数覆盖配置
    """
    
    # 默认配置
    defaults: Dict[str, Any] = field(default_factory=lambda: {
        'hash_algorithm': 'md5',
        'interactive': False,
        'trash_enabled': True,
        'confirm_before_delete': True,
        'follow_symlinks': False,
        'include_hidden': False,
        'max_depth': -1,
        'min_size': 0,
        'max_size': -1,
        'include_patterns': [],
        'exclude_patterns': ['.git/*', 'node_modules/*', '*.tmp'],
        'report_format': 'html',
        'output_dir': './reports',
        'threads': 4,
        'chunk_size': 8192,
        'dry_run': True,
        'verbose': False,
        'quiet': False,
    })
    
    def __init__(self, config_path: Optional[str] = None):
        """
        初始化配置

        Args:
            config_path: 配置文件路径
        """
        self.config = self.defaults.copy()
        
        # 尝试加载配置文件
        if config_path:
            self.load_from_file(config_path)
        else:
            # 尝试从默认位置加载
            self._load_default_config()
    
    def _load_default_config(self):
        """从默认位置加载配置"""
        # 确定配置文件路径
        home = Path.home()
        config_paths = [
            home / '.config' / 'duplicate-finder' / 'config.yaml',
            home / '.duplicate-finder.yaml',
            Path.cwd() / '.duplicate-finder.yaml',
        ]
        
        for config_path in config_paths:
            if config_path.exists():
                self.load_from_file(str(config_path))
                break
    
    def load_from_file(self, config_path: str):
        """
        从文件加载配置

        Args:
            config_path: 配置文件路径
        """
        config_file = Path(config_path)
        
        if not config_file.exists():
            raise FileNotFoundError(f"配置文件不存在: {config_path}")
        
        try:
            with open(config_file, 'r', encoding='utf-8') as f:
                file_config = yaml.safe_load(f) or {}
            
            # 合并配置
            self.config.update(file_config)
        
        except yaml.YAMLError as e:
            raise ValueError(f"配置文件格式错误: {e}")
        except IOError as e:
            raise IOError(f"无法读取配置文件: {e}")
    
    def save_to_file(self, config_path: str):
        """
        保存配置到文件

        Args:
            config_path: 配置文件路径
        """
        config_file = Path(config_path)
        config_file.parent.mkdir(parents=True, exist_ok=True)
        
        try:
            with open(config_file, 'w', encoding='utf-8') as f:
                yaml.dump(self.config, f, default_flow_style=False, allow_unicode=True)
        
        except IOError as e:
            raise IOError(f"无法写入配置文件: {e}")
    
    def get(self, key: str, default: Any = None) -> Any:
        """
        获取配置值

        Args:
            key: 配置键
            default: 默认值

        Returns:
            配置值
        """
        return self.config.get(key, default)
    
    def set(self, key: str, value: Any):
        """
        设置配置值

        Args:
            key: 配置键
            value: 配置值
        """
        self.config[key] = value
    
    def update(self, updates: Dict[str, Any]):
        """
        批量更新配置

        Args:
            updates: 更新的配置字典
        """
        # 只更新非 None 的值
        updates = {k: v for k, v in updates.items() if v is not None}
        self.config.update(updates)
    
    def to_dict(self) -> Dict[str, Any]:
        """
        转换为字典

        Returns:
            配置字典
        """
        return self.config.copy()
    
    def reset(self):
        """重置为默认配置"""
        self.config = self.defaults.copy()
    
    def validate(self) -> bool:
        """
        验证配置的有效性

        Returns:
            True 如果配置有效
        """
        # 验证哈希算法
        valid_algorithms = ['md5', 'sha1', 'sha256']
        if self.config.get('hash_algorithm') not in valid_algorithms:
            return False
        
        # 验证线程数
        threads = self.config.get('threads', 1)
        if not isinstance(threads, int) or threads < 1:
            return False
        
        # 验证块大小
        chunk_size = self.config.get('chunk_size', 1024)
        if not isinstance(chunk_size, int) or chunk_size < 1:
            return False
        
        return True
    
    @classmethod
    def create_default(cls, config_path: str) -> 'Config':
        """
        创建默认配置文件

        Args:
            config_path: 配置文件路径

        Returns:
            Config 对象
        """
        config = cls()
        config.save_to_file(config_path)
        return config


def get_config_dir() -> Path:
    """
    获取配置目录路径

    Returns:
        配置目录路径
    """
    if os.name == 'nt':  # Windows
        config_dir = Path(os.environ.get('APPDATA', '')) / 'duplicate-finder'
    else:  # macOS / Linux
        config_home = os.environ.get('XDG_CONFIG_HOME', '')
        if config_home:
            config_dir = Path(config_home) / 'duplicate-finder'
        else:
            config_dir = Path.home() / '.config' / 'duplicate-finder'
    
    config_dir.mkdir(parents=True, exist_ok=True)
    return config_dir


def get_config_path() -> Path:
    """
    获取默认配置文件路径

    Returns:
        配置文件路径
    """
    config_dir = get_config_dir()
    return config_dir / 'config.yaml'


def ensure_config_exists() -> Config:
    """
    确保配置文件存在，不存在则创建

    Returns:
        Config 对象
    """
    config_path = get_config_path()
    
    if config_path.exists():
        return Config(str(config_path))
    else:
        return Config.create_default(str(config_path))
