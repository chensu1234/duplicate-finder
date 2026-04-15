"""
报告生成模块

负责生成 HTML、JSON、CSV 格式的去重报告
"""

import os
import json
import csv
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Optional
from jinja2 import Template

from dup_finder.config import Config


class ReportGenerator:
    """
    报告生成器
    
    支持多种格式的报告输出
    """
    
    def __init__(self, config: Config):
        """
        初始化报告生成器

        Args:
            config: 配置对象
        """
        self.config = config
        self.report_format = config.get('report_format', 'html')
    
    def generate_report(self, duplicates: List[List[str]],
                       output_path: str,
                       format: str = 'html') -> str:
        """
        生成去重报告

        Args:
            duplicates: 重复文件组列表
            output_path: 输出文件路径
            format: 报告格式 ('html', 'json', 'csv')

        Returns:
            生成的报告文件路径
        """
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        if format == 'html':
            return self._generate_html(duplicates, output_path)
        elif format == 'json':
            return self._generate_json(duplicates, output_path)
        elif format == 'csv':
            return self._generate_csv(duplicates, output_path)
        else:
            raise ValueError(f"不支持的报告格式: {format}")
    
    def _generate_html(self, duplicates: List[List[str]],
                       output_path: Path) -> str:
        """
        生成 HTML 报告

        Args:
            duplicates: 重复文件组列表
            output_path: 输出文件路径

        Returns:
            生成的报告文件路径
        """
        # 计算统计信息
        total_groups = len(duplicates)
        total_files = sum(len(group) for group in duplicates)
        total_dupes = sum(len(group) - 1 for group in duplicates)
        recoverable = sum(
            os.path.getsize(group[0]) * (len(group) - 1)
            for group in duplicates
        )
        
        # HTML 模板
        html_template = Template("""
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Duplicate Finder 报告 - {{ timestamp }}</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body {
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
            line-height: 1.6;
            color: #333;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            padding: 20px;
        }
        .container {
            max-width: 1200px;
            margin: 0 auto;
            background: white;
            border-radius: 10px;
            box-shadow: 0 10px 30px rgba(0,0,0,0.3);
            overflow: hidden;
        }
        .header {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 40px;
            text-align: center;
        }
        .header h1 { font-size: 2.5em; margin-bottom: 10px; }
        .header p { opacity: 0.9; }
        .stats {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 20px;
            padding: 40px;
            background: #f8f9fa;
        }
        .stat-card {
            background: white;
            padding: 20px;
            border-radius: 8px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
            text-align: center;
        }
        .stat-card h3 {
            color: #667eea;
            font-size: 2em;
            margin-bottom: 5px;
        }
        .stat-card p { color: #666; font-size: 0.9em; }
        .content { padding: 40px; }
        .group {
            background: #f8f9fa;
            border-radius: 8px;
            padding: 20px;
            margin-bottom: 20px;
            border-left: 4px solid #667eea;
        }
        .group-header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 15px;
        }
        .group-header h3 { color: #667eea; }
        .file-list {
            list-style: none;
        }
        .file-item {
            background: white;
            padding: 10px 15px;
            margin-bottom: 8px;
            border-radius: 4px;
            display: flex;
            justify-content: space-between;
            align-items: center;
        }
        .file-item.original {
            border-left: 4px solid #28a745;
        }
        .file-item.duplicate {
            border-left: 4px solid #dc3545;
        }
        .file-path {
            font-family: monospace;
            font-size: 0.9em;
            color: #555;
            flex: 1;
        }
        .file-meta {
            text-align: right;
            font-size: 0.85em;
            color: #777;
        }
        .footer {
            text-align: center;
            padding: 20px;
            background: #f8f9fa;
            color: #666;
            font-size: 0.9em;
        }
        .badge {
            display: inline-block;
            padding: 4px 8px;
            border-radius: 4px;
            font-size: 0.8em;
            font-weight: bold;
        }
        .badge-original { background: #d4edda; color: #155724; }
        .badge-duplicate { background: #f8d7da; color: #721c24; }
        @media (max-width: 768px) {
            .stats { grid-template-columns: 1fr; }
            .file-item { flex-direction: column; text-align: left; }
            .file-meta { text-align: left; margin-top: 5px; }
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🔍 Duplicate Finder 报告</h1>
            <p>生成时间: {{ timestamp }}</p>
        </div>
        
        <div class="stats">
            <div class="stat-card">
                <h3>{{ total_groups }}</h3>
                <p>重复文件组</p>
            </div>
            <div class="stat-card">
                <h3>{{ total_dupes }}</h3>
                <p>重复文件数</p>
            </div>
            <div class="stat-card">
                <h3>{{ recoverable }}</h3>
                <p>可释放空间</p>
            </div>
            <div class="stat-card">
                <h3>{{ total_files }}</h3>
                <p>涉及文件总数</p>
            </div>
        </div>
        
        <div class="content">
            <h2>重复文件详情</h2>
            {% for group in groups[:20] %}
            <div class="group">
                <div class="group-header">
                    <h3>重复组 #{{ loop.index }}</h3>
                    <span>可释放: {{ group.recoverable }}</span>
                </div>
                <ul class="file-list">
                    {% for file in group.files %}
                    <li class="file-item {{ 'original' if loop.first else 'duplicate' }}">
                        <span class="file-path">{{ file.path }}</span>
                        <span class="file-meta">
                            {{ file.size }} • {{ file.mtime }}
                        </span>
                    </li>
                    {% endfor %}
                </ul>
            </div>
            {% endfor %}
            {% if groups|length > 20 %}
            <p style="text-align: center; color: #666;">
                ... 还有 {{ groups|length - 20 }} 组重复文件未显示 ...
            </p>
            {% endif %}
        </div>
        
        <div class="footer">
            <p>由 Duplicate Finder 生成 • <a href="https://github.com/yourusername/duplicate-finder" style="color: #667eea;">GitHub</a></p>
        </div>
    </div>
</body>
</html>
        """)
        
        # 准备数据
        groups_data = []
        for group in duplicates:
            files_data = []
            for idx, filepath in enumerate(group):
                size = os.path.getsize(filepath)
                mtime = datetime.fromtimestamp(os.path.getmtime(filepath))
                mtime_str = mtime.strftime('%Y-%m-%d %H:%M:%S')
                size_str = self._format_size(size)
                
                files_data.append({
                    'path': filepath,
                    'size': size_str,
                    'mtime': mtime_str,
                })
            
            group_size = os.path.getsize(group[0])
            recoverable = self._format_size(group_size * (len(group) - 1))
            
            groups_data.append({
                'files': files_data,
                'recoverable': recoverable,
            })
        
        # 渲染模板
        html_content = html_template.render(
            timestamp=datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            total_groups=total_groups,
            total_dupes=total_dupes,
            total_files=total_files,
            recoverable=self._format_size(recoverable),
            groups=groups_data,
        )
        
        # 写入文件
        output_path.write_text(html_content, encoding='utf-8')
        
        return str(output_path)
    
    def _generate_json(self, duplicates: List[List[str]],
                        output_path: Path) -> str:
        """
        生成 JSON 报告

        Args:
            duplicates: 重复文件组列表
            output_path: 输出文件路径

        Returns:
            生成的报告文件路径
        """
        data = {
            'generated_at': datetime.now().isoformat(),
            'version': '1.0.0',
            'summary': {
                'total_groups': len(duplicates),
                'total_files': sum(len(group) for group in duplicates),
                'duplicate_files': sum(len(group) - 1 for group in duplicates),
                'recoverable_size': sum(
                    os.path.getsize(group[0]) * (len(group) - 1)
                    for group in duplicates
                ),
            },
            'groups': []
        }
        
        for idx, group in enumerate(duplicates, 1):
            size = os.path.getsize(group[0]) if group else 0
            
            group_data = {
                'id': idx,
                'hash_value': '',  # 可选：添加哈希值
                'file_size': size,
                'file_count': len(group),
                'recoverable_size': size * (len(group) - 1),
                'files': []
            }
            
            for filepath in group:
                stat = os.stat(filepath)
                group_data['files'].append({
                    'path': filepath,
                    'size': stat.st_size,
                    'modified': stat.st_mtime,
                    'is_original': filepath == group[0],
                })
            
            data['groups'].append(group_data)
        
        output_path.write_text(
            json.dumps(data, indent=2, ensure_ascii=False),
            encoding='utf-8'
        )
        
        return str(output_path)
    
    def _generate_csv(self, duplicates: List[List[str]],
                      output_path: Path) -> str:
        """
        生成 CSV 报告

        Args:
            duplicates: 重复文件组列表
            output_path: 输出文件路径

        Returns:
            生成的报告文件路径
        """
        with output_path.open('w', newline='', encoding='utf-8') as csvfile:
            writer = csv.writer(csvfile)
            
            # 写入表头
            writer.writerow([
                '组ID',
                '文件路径',
                '文件大小',
                '修改时间',
                '是否原件',
                '哈希值'
            ])
            
            # 写入数据
            for idx, group in enumerate(duplicates, 1):
                for filepath in group:
                    stat = os.stat(filepath)
                    mtime = datetime.fromtimestamp(stat.st_mtime)
                    mtime_str = mtime.strftime('%Y-%m-%d %H:%M:%S')
                    
                    writer.writerow([
                        idx,
                        filepath,
                        stat.st_size,
                        mtime_str,
                        filepath == group[0],
                        ''  # 可选：添加哈希值
                    ])
        
        return str(output_path)
    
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


def generate_summary_text(duplicates: List[List[str]]) -> str:
    """
    生成文本格式的摘要报告

    Args:
        duplicates: 重复文件组列表

    Returns:
        摘要报告文本
    """
    total_groups = len(duplicates)
    total_dupes = sum(len(group) - 1 for group in duplicates)
    recoverable = sum(
        os.path.getsize(group[0]) * (len(group) - 1)
        for group in duplicates
    )
    
    lines = [
        "=" * 60,
        "Duplicate Finder 摘要报告",
        "=" * 60,
        f"生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        "",
        "统计信息:",
        f"  重复文件组: {total_groups}",
        f"  重复文件数: {total_dupes}",
        f"  可释放空间: {format_size(recoverable)}",
        "",
        "=" * 60,
    ]
    
    return "\n".join(lines)


def format_size(size_bytes: int) -> str:
    """
    格式化文件大小（全局函数）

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
