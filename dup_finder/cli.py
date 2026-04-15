"""
命令行接口模块

提供 dup-finder 命令行工具的接口实现
"""

import sys
import os
from pathlib import Path
from typing import Optional
import click
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.progress import Progress, SpinnerColumn, TextColumn

from dup_finder.scanner import FileScanner
from dup_finder.hasher import FileHasher
from dup_finder.comparator import FileComparator
from dup_finder.cleaner import FileCleaner
from dup_finder.reporter import ReportGenerator
from dup_finder.config import Config

# 初始化 Rich Console
console = Console()

# 版本信息
VERSION = "1.0.0"


def print_banner():
    """打印启动横幅"""
    banner = """
    ╔═════════════════════════════════════════════════════════╗
    ║         Duplicate Finder v{}                    ║
    ║       快速、高效的文件去重和清理工具                    ║
    ╚═════════════════════════════════════════════════════════╝
    """.format(VERSION)
    console.print(banner, style="bold cyan")


@click.group()
@click.version_option(version=VERSION)
def main():
    """
    Duplicate Finder - 快速、高效的文件去重和清理工具

    使用方法:
        dup-finder scan [目录]        - 扫描重复文件
        dup-finder clean [目录]       - 自动清理重复文件
        dup-finder report [文件]      - 查看报告
    """
    pass


@main.command()
@click.argument('directory', type=click.Path(exists=True), default='.')
@click.option('--hash', '-H', type=click.Choice(['md5', 'sha1', 'sha256']),
              default='md5', help='哈希算法')
@click.option('--min-size', '-m', type=str, default='0', help='最小文件大小 (如 1M, 100K)')
@click.option('--max-size', '-M', type=str, default='-1', help='最大文件大小')
@click.option('--exclude', '-e', multiple=True, help='排除的目录/文件模式')
@click.option('--include', '-i', multiple=True, help='包含的文件模式')
@click.option('--threads', '-t', type=int, default=4, help='线程数')
@click.option('--output', '-o', type=click.Path(), help='输出报告路径')
@click.option('--format', '-f', type=click.Choice(['html', 'json', 'csv']),
              default='html', help='报告格式')
@click.option('--interactive', '-I', is_flag=True, help='交互式模式')
@click.option('--hardlink', is_flag=True, help='使用硬链接替代重复文件')
@click.option('--trash', is_flag=True, help='移动到回收站而不是删除')
@click.option('--dry-run', '-d', is_flag=True, default=True, help='预览模式（不删除）')
@click.option('--config', '-c', type=click.Path(), help='配置文件路径')
@click.option('--verbose', '-v', is_flag=True, help='详细输出')
@click.option('--quiet', '-q', is_flag=True, help='静默模式')
def scan(directory: str, hash: str, min_size: str, max_size: str,
         exclude: tuple, include: tuple, threads: int, output: Optional[str],
         format: str, interactive: bool, hardlink: bool, trash: bool,
         dry_run: bool, config: Optional[str], verbose: bool, quiet: bool):
    """
    扫描目录查找重复文件

    DIRECTORY: 要扫描的目录路径（默认为当前目录）
    """
    if not quiet:
        print_banner()
    
    # 加载配置
    try:
        cfg = Config(config_path=config)
        cfg.update({
            'hash_algorithm': hash,
            'min_size': parse_size(min_size),
            'max_size': parse_size(max_size),
            'exclude_patterns': list(exclude) or cfg.get('exclude_patterns', []),
            'include_patterns': list(include) or cfg.get('include_patterns', []),
            'threads': threads,
            'interactive': interactive,
            'dry_run': dry_run,
            'verbose': verbose,
        })
    except Exception as e:
        console.print(f"[red]配置加载失败: {e}[/red]")
        sys.exit(1)
    
    # 扫描文件
    scanner = FileScanner(cfg)
    if not quiet:
        console.print(f"[cyan]扫描目录: {Path(directory).resolve()}[/cyan]")
    
    files = scanner.scan(directory)
    if not files:
        console.print("[yellow]未找到符合条件的文件[/yellow]")
        return
    
    console.print(f"[green]找到 {len(files)} 个文件[/green]")
    
    # 计算哈希
    hasher = FileHasher(cfg)
    if not quiet:
        console.print("[cyan]计算文件哈希值...[/cyan]")
    
    file_hashes = hasher.compute_hashes(files)
    
    # 比较文件
    comparator = FileComparator(cfg)
    duplicates = comparator.find_duplicates(file_hashes)
    
    if not duplicates:
        console.print("[green]未发现重复文件！[/green]")
        return
    
    # 显示结果
    display_duplicates(duplicates, verbose)
    
    # 生成报告
    if output:
        reporter = ReportGenerator(cfg)
        reporter.generate_report(duplicates, output, format)
        console.print(f"[green]报告已生成: {output}[/green]")
    
    # 清理重复文件
    if not dry_run and (hardlink or trash or interactive):
        cleaner = FileCleaner(cfg)
        
        if interactive:
            cleaned = cleaner.clean_interactive(duplicates)
        elif hardlink:
            cleaned = cleaner.clean_hardlinks(duplicates)
        else:
            cleaned = cleaner.clean_to_trash(duplicates)
        
        console.print(f"[green]清理完成: {cleaned} 个文件[/green]")
    elif dry_run:
        console.print("[yellow]预览模式: 使用 --no-dry-run 来实际删除文件[/yellow]")


@main.command()
@click.argument('directory', type=click.Path(exists=True))
@click.option('--min-size', '-m', type=str, default='0', help='最小文件大小')
@click.option('--trash', is_flag=True, help='移动到回收站')
@click.option('--force', is_flag=True, help='跳过确认')
@click.option('--config', '-c', type=click.Path(), help='配置文件路径')
def clean(directory: str, min_size: str, trash: bool, force: bool,
          config: Optional[str]):
    """
    自动清理重复文件（保留每个组中最旧的文件）
    
    DIRECTORY: 要清理的目录路径
    """
    print_banner()
    
    # 加载配置
    cfg = Config(config_path=config)
    cfg.update({
        'min_size': parse_size(min_size),
        'trash_enabled': trash,
        'dry_run': False,
        'confirm_before_delete': not force,
    })
    
    console.print(f"[yellow]警告: 此操作将删除重复文件[/yellow]")
    if not force:
        click.confirm('是否继续？', abort=True)
    
    # 扫描和清理
    scanner = FileScanner(cfg)
    files = scanner.scan(directory)
    
    hasher = FileHasher(cfg)
    file_hashes = hasher.compute_hashes(files)
    
    comparator = FileComparator(cfg)
    duplicates = comparator.find_duplicates(file_hashes)
    
    cleaner = FileCleaner(cfg)
    cleaned = cleaner.clean_auto(duplicates)
    
    console.print(f"[green]清理完成: {cleaned} 个重复文件已删除[/green]")


@main.command()
@click.argument('report_file', type=click.Path(exists=True))
def report(report_file: str):
    """
    查看生成的去重报告

    REPORT_FILE: 报告文件路径
    """
    print_banner()
    
    path = Path(report_file)
    
    if path.suffix == '.json':
        import json
        with open(path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        console.print_json(data)
    else:
        console.print(f"[yellow]HTML 报告: file://{path.resolve()}[/yellow]")
        console.print("[cyan]请在浏览器中打开查看[/cyan]")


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


def display_duplicates(duplicates: list, verbose: bool = False):
    """
    显示重复文件结果

    Args:
        duplicates: 重复文件组列表
        verbose: 是否显示详细信息
    """
    if not duplicates:
        return
    
    total_dupes = sum(len(group) - 1 for group in duplicates)
    total_size = sum(
        sum(os.path.getsize(f) for f in group) - os.path.getsize(group[0])
        for group in duplicates
    )
    
    # 统计信息面板
    stats = f"""
    [cyan]重复文件组数:[/cyan] {len(duplicates)}
    [cyan]重复文件总数:[/cyan] {total_dupes}
    [cyan]可释放空间:[/cyan] {format_size(total_size)}
    """
    console.print(Panel(stats, title="扫描结果", style="bold"))
    
    # 重复文件表格
    table = Table(show_header=True, header_style="bold magenta")
    table.add_column("组", style="dim", width=6)
    table.add_column("文件路径", min_width=50)
    table.add_column("大小", justify="right")
    table.add_column("哈希", style="dim")
    
    for idx, group in enumerate(duplicates[:10], 1):  # 只显示前10组
        for file_idx, filepath in enumerate(group, 1):
            size = os.path.getsize(filepath)
            if file_idx == 1:
                style = ""
                marker = "✓"
            else:
                style = "red"
                marker = "✗"
            
            # 显示文件哈希的前8位
            import hashlib
            with open(filepath, 'rb') as f:
                hash_short = hashlib.md5(f.read(8192)).hexdigest()[:8]
            
            table.add_row(
                str(idx) if file_idx == 1 else "",
                f"{marker} {filepath}",
                format_size(size),
                hash_short if verbose else ""
            )
    
    console.print(table)
    
    if len(duplicates) > 10:
        console.print(f"[dim]... 还有 {len(duplicates) - 10} 组重复文件[/dim]")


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


if __name__ == '__main__':
    main()
