# Duplicate Finder

![Python Version](https://img.shields.io/badge/python-3.8+-blue.svg)
![License](https://img.shields.io/badge/license-MIT-green.svg)
![GitHub Actions](https://img.shields.io/badge/GitHub%20Actions-passing-brightgreen.svg)

快速、高效的文件去重和清理工具，支持交互式删除、硬链接和多种哈希算法。

## ✨ 特性

- 🚀 **高性能** - 使用多线程和增量哈希计算，支持百万级文件扫描
- 🎯 **精准去重** - 支持 MD5、SHA1、SHA256 多种哈希算法
- 💾 **智能存储** - 支持删除、硬链接、移动到回收站多种清理方式
- 🔍 **灵活过滤** - 按文件大小、类型、修改时间、正则表达式过滤
- 📊 **详细报告** - 生成 HTML/JSON 格式的去重报告
- 🖥️ **交互式界面** - 支持彩色输出和进度条
- ⚙️ **可配置** - 丰富的配置文件和命令行选项
- 🔐 **安全优先** - 默认预览模式，避免误删除
- 🌐 **跨平台** - 支持 macOS、Linux、Windows

## 🏃 快速开始

### 安装

```bash
# 使用 pip 安装
pip install duplicate-finder

# 或从源码安装
git clone https://github.com/yourusername/duplicate-finder.git
cd duplicate-finder
pip install -e .
```

### 基本使用

```bash
# 扫描当前目录，查找重复文件
dup-finder scan

# 扫描指定目录
dup-finder scan /path/to/directory

# 交互式删除重复文件
dup-finder scan --interactive

# 使用硬链接替代重复文件
dup-finder scan --hardlink

# 生成 HTML 报告
dup-finder scan --report report.html

# 仅查找大于 1MB 的重复文件
dup-finder scan --min-size 1M

# 排除特定目录
dup-finder scan --exclude .git,node_modules
```

### 快速清理

```bash
# 自动删除重复文件（保留每个组中最旧的文件）
dup-finder clean /path/to/directory

# 移动到回收站而不是直接删除
dup-finder clean --trash /path/to/directory
```

## ⚙️ 配置说明

配置文件位置：
- Linux/macOS: `~/.config/duplicate-finder/config.yaml`
- Windows: `%APPDATA%\duplicate-finder\config.yaml`

### 示例配置

```yaml
# 哈希算法：md5, sha1, sha256
hash_algorithm: md5

# 默认行为
interactive: true
trash_enabled: true
confirm_before_delete: true

# 扫描选项
follow_symlinks: false
include_hidden: false
max_depth: -1  # -1 表示无限深度

# 过滤规则
min_size: 0  # 字节
max_size: -1  # -1 表示无限制
include_patterns:
  - "*.py"
  - "*.jpg"
  - "*.png"
exclude_patterns:
  - ".git/*"
  - "node_modules/*"
  - "*.tmp"

# 报告选项
report_format: html  # html, json, csv
output_dir: "./reports"

# 性能选项
threads: 4
chunk_size: 8192  # 哈希计算的块大小
```

## 📋 命令行选项

| 选项 | 简写 | 说明 | 默认值 |
|------|------|------|--------|
| `--hash` | `-H` | 哈希算法 | `md5` |
| `--min-size` | `-m` | 最小文件大小 | `0` |
| `--max-size` | `-M` | 最大文件大小 | `-1` |
| `--exclude` | `-e` | 排除目录/文件模式 | 无 |
| `--include` | `-i` | 包含文件模式 | 无 |
| `--threads` | `-t` | 线程数 | `4` |
| `--output` | `-o` | 输出报告路径 | 无 |
| `--format` | `-f` | 报告格式 | `html` |
| `--interactive` | `-I` | 交互式模式 | `false` |
| `--hardlink` | 无 | 使用硬链接 | `false` |
| `--trash` | 无 | 移动到回收站 | `false` |
| `--dry-run` | `-d` | 预览模式（不删除） | `true` |
| `--config` | `-c` | 配置文件路径 | 默认配置 |
| `--verbose` | `-v` | 详细输出 | `false` |
| `--quiet` | `-q` | 静默模式 | `false` |

## 📁 项目结构

```
duplicate-finder/
├── .github/
│   └── workflows/
│       └── ci.yml          # CI/CD 配置
├── bin/
│   └── dup-finder          # 命令行入口
├── config/
│   └── config.yaml         # 默认配置
├── docs/
│   ├── architecture.md     # 架构文档
│   └── api.md              # API 文档
├── dup_finder/
│   ├── __init__.py
│   ├── cli.py              # 命令行接口
│   ├── scanner.py          # 文件扫描器
│   ├── hasher.py           # 哈希计算
│   ├── comparator.py       # 文件比较
│   ├── cleaner.py          # 清理操作
│   ├── reporter.py         # 报告生成
│   ├── config.py           # 配置管理
│   └── utils.py            # 工具函数
├── tests/
│   ├── __init__.py
│   ├── test_scanner.py
│   ├── test_hasher.py
│   ├── test_comparator.py
│   └── test_cleaner.py
├── examples/
│   ├── basic_scan.py
│   └── advanced_clean.py
├── requirements.txt
├── setup.py
├── pyproject.toml
├── README.md
├── CHANGELOG.md
└── LICENSE
```

## 📝 CHANGELOG

### [1.0.0] - 2026-04-15

#### Added
- 初始版本发布
- 文件扫描和哈希计算
- 交互式删除和硬链接功能
- HTML/JSON 报告生成
- 配置文件支持
- 多线程性能优化

#### Features
- 支持 MD5/SHA1/SHA256 哈希算法
- 灵活的文件过滤和正则匹配
- 安全的删除确认机制
- 彩色终端输出和进度条
- 跨平台支持

## 📄 许可证

本项目采用 MIT 许可证 - 详见 [LICENSE](LICENSE) 文件。

## 🤝 贡献

欢迎贡献！请先阅读 [CONTRIBUTING.md](CONTRIBUTING.md)。

1. Fork 本仓库
2. 创建特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 开启 Pull Request

## 📧 联系方式

- 项目主页：https://github.com/yourusername/duplicate-finder
- 问题反馈：https://github.com/yourusername/duplicate-finder/issues

---

Made with ❤️ by [Your Name]
