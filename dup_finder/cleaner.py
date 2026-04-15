"""
文件清理模块

负责删除重复文件、创建硬链接等清理操作
"""

import os
import shutil
from pathlib import Path
from typing import List, Optional
from dataclasses import dataclass

from dup_finder.config import Config

try:
    from send2trash import send2trash
    TRASH_AVAILABLE = True
except ImportError:
    TRASH_AVAILABLE = False


@dataclass
class CleanResult:
    """清理结果数据类"""
    deleted: int = 0
    hardlinked: int = 0
    moved_to_trash: int = 0
    failed: int = 0
    space_freed: int = 0


class FileCleaner:
    """
    文件清理器
    
    提供多种清理重复文件的方法
    """
    
    def __init__(self, config: Config):
        """
        初始化文件清理器

        Args:
            config: 配置对象
        """
        self.config = config
        self.dry_run = config.get('dry_run', True)
        self.trash_enabled = config.get('trash_enabled', False)
        self.confirm_before_delete = config.get('confirm_before_delete', True)
    
    def clean_interactive(self, duplicates: List[List[str]]) -> int:
        """
        交互式清理重复文件

        对于每个重复文件组，询问用户要删除哪些文件

        Args:
            duplicates: 重复文件组列表

        Returns:
            清理的文件数量
        """
        if self.dry_run:
            print("[黄色]预览模式: 不会实际删除文件[/黄色]")
            return 0
        
        total_cleaned = 0
        
        from rich.console import Console
        from rich.table import Table
        from rich.prompt import Prompt
        
        console = Console()
        
        for group_idx, group in enumerate(duplicates, 1):
            if len(group) <= 1:
                continue
            
            console.print(f"\n[cyan]重复组 #{group_idx}[/cyan]")
            
            # 显示文件列表
            table = Table(show_header=True)
            table.add_column("序号", style="dim", width=6)
            table.add_column("文件路径", min_width=50)
            table.add_column("大小", justify="right")
            table.add_column("修改时间")
            
            for idx, filepath in enumerate(group, 1):
                size = os.path.getsize(filepath)
                mtime = os.path.getmtime(filepath)
                import datetime
                mtime_str = datetime.datetime.fromtimestamp(mtime).strftime('%Y-%m-%d %H:%M:%S')
                size_str = self._format_size(size)
                
                table.add_row(str(idx), filepath, size_str, mtime_str)
            
            console.print(table)
            
            # 询问用户
            prompt_msg = "选择要删除的文件（用逗号分隔，如 '1,2,3'），或 'a' 删除全部，'s' 跳过，'q' 退出: "
            choice = Prompt.ask(prompt_msg, default='s')
            
            if choice.lower() == 'q':
                break
            elif choice.lower() == 's':
                continue
            elif choice.lower() == 'a':
                # 删除除第一个文件外的所有文件
                files_to_delete = group[1:]
            else:
                # 解析用户选择的序号
                try:
                    indices = [int(x.strip()) - 1 for x in choice.split(',')]
                    files_to_delete = [group[i] for i in indices if 0 <= i < len(group)]
                except (ValueError, IndexError):
                    console.print("[red]无效的选择，跳过此组[/red]")
                    continue
            
            # 确认
            if self.confirm_before_delete:
                if not self._confirm_delete(files_to_delete):
                    continue
            
            # 执行删除
            for filepath in files_to_delete:
                try:
                    if self.trash_enabled and TRASH_AVAILABLE:
                        send2trash(filepath)
                    else:
                        os.remove(filepath)
                    total_cleaned += 1
                    console.print(f"[green]✓ 已删除: {filepath}[/green]")
                except Exception as e:
                    console.print(f"[red]✗ 删除失败 {filepath}: {e}[/red]")
        
        return total_cleaned
    
    def clean_hardlinks(self, duplicates: List[List[str]]) -> int:
        """
        使用硬链接替代重复文件

        保留组中的第一个文件，将其他文件替换为指向它的硬链接

        Args:
            duplicates: 重复文件组列表

        Returns:
            创建的硬链接数量
        """
        if self.dry_run:
            print("[黄色]预览模式: 不会实际创建硬链接[/黄色]")
            return 0
        
        total_hardlinked = 0
        
        for group in duplicates:
            if len(group) <= 1:
                continue
            
            # 第一个文件作为源
            source_file = group[0]
            
            for target_file in group[1:]:
                try:
                    # 删除目标文件
                    os.remove(target_file)
                    
                    # 创建硬链接
                    os.link(source_file, target_file)
                    total_hardlinked += 1
                    print(f"[绿色]✓ 硬链接: {target_file} -> {source_file}[/绿色]")
                except Exception as e:
                    print(f"[红色]✗ 硬链接失败 {target_file}: {e}[/红色]")
        
        return total_hardlinked
    
    def clean_to_trash(self, duplicates: List[List[str]]) -> int:
        """
        将重复文件移动到回收站

        Args:
            duplicates: 重复文件组列表

        Returns:
            移动的文件数量
        """
        if not TRASH_AVAILABLE:
            print("[黄色]send2trash 模块未安装，将直接删除文件[/黄色]")
            print("[黄色]安装: pip install send2trash[/黄色]")
            return self.clean_delete(duplicates)
        
        if self.dry_run:
            print("[黄色]预览模式: 不会实际移动文件[/黄色]")
            return 0
        
        total_moved = 0
        
        for group in duplicates:
            # 保留第一个文件，移动其余的
            for filepath in group[1:]:
                try:
                    send2trash(filepath)
                    total_moved += 1
                    print(f"[绿色]✓ 移至回收站: {filepath}[/绿色]")
                except Exception as e:
                    print(f"[红色]✗ 移动失败 {filepath}: {e}[/红色]")
        
        return total_moved
    
    def clean_delete(self, duplicates: List[List[str]]) -> int:
        """
        直接删除重复文件

        Args:
            duplicates: 重复文件组列表

        Returns:
            删除的文件数量
        """
        if self.dry_run:
            print("[黄色]预览模式: 不会实际删除文件[/黄色]")
            return 0
        
        total_deleted = 0
        
        for group in duplicates:
            # 保留第一个文件，删除其余的
            for filepath in group[1:]:
                try:
                    os.remove(filepath)
                    total_deleted += 1
                    print(f"[绿色]✓ 已删除: {filepath}[/绿色]")
                except Exception as e:
                    print(f"[红色]✗ 删除失败 {filepath}: {e}[/红色]")
        
        return total_deleted
    
    def clean_auto(self, duplicates: List[List[str]]) -> int:
        """
        自动清理重复文件（保留每个组中最旧的文件）

        Args:
            duplicates: 重复文件组列表

        Returns:
            清理的文件数量
        """
        result = CleanResult()
        
        if self.trash_enabled and TRASH_AVAILABLE:
            for group in duplicates:
                for filepath in group[1:]:
                    try:
                        send2trash(filepath)
                        result.moved_to_trash += 1
                        result.space_freed += os.path.getsize(filepath)
                    except Exception as e:
                        result.failed += 1
        else:
            for group in duplicates:
                for filepath in group[1:]:
                    try:
                        os.remove(filepath)
                        result.deleted += 1
                        result.space_freed += os.path.getsize(filepath)
                    except Exception as e:
                        result.failed += 1
        
        print(f"[绿色]清理完成: {result.deleted + result.moved_to_trash} 个文件[/绿色]")
        print(f"[青色]释放空间: {self._format_size(result.space_freed)}[/青色]")
        if result.failed > 0:
            print(f"[红色]失败: {result.failed} 个文件[/红色]")
        
        return result.deleted + result.moved_to_trash
    
    def _confirm_delete(self, files: List[str]) -> bool:
        """
        确认删除操作

        Args:
            files: 要删除的文件列表

        Returns:
            True 如果确认删除
        """
        if not files:
            return False
        
        print(f"\n[黄色]将要删除 {len(files)} 个文件:[/黄色]")
        for filepath in files:
            print(f"  - {filepath}")
        
        print(f"[青色]可释放空间: {self._format_size(sum(os.path.getsize(f) for f in files))}[/青色]")
        
        answer = input("[黄色]确认删除? [y/N]: [/黄色]")
        return answer.lower() == 'y'
    
    def _format_size(self, size_bytes: int) -> str:
        """
        格式化文件大小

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


def safe_delete(filepath: str, use_trash: bool = True) -> bool:
    """
    安全删除文件（支持回收站）

    Args:
        filepath: 文件路径
        use_trash: 是否使用回收站

    Returns:
        True 如果删除成功
    """
    try:
        if use_trash and TRASH_AVAILABLE:
            send2trash(filepath)
        else:
            os.remove(filepath)
        return True
    except Exception:
        return False


def backup_before_delete(filepath: str, backup_dir: str) -> Optional[str]:
    """
    在删除前备份文件

    Args:
        filepath: 文件路径
        backup_dir: 备份目录

    Returns:
        备份文件路径，失败返回 None
    """
    try:
        backup_path = Path(backup_dir)
        backup_path.mkdir(parents=True, exist_ok=True)
        
        # 保持相对路径结构
        rel_path = Path(filepath).name
        dest = backup_path / rel_path
        
        # 处理重名
        counter = 1
        while dest.exists():
            stem = Path(filepath).stem
            suffix = Path(filepath).suffix
            dest = backup_path / f"{stem}_{counter}{suffix}"
            counter += 1
        
        shutil.copy2(filepath, dest)
        return str(dest)
    
    except Exception:
        return None
