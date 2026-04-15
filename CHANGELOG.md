# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.0.0] - 2026-04-15

### Added

#### Core Features
- 📁 文件扫描器 - 递归扫描目录，支持深度控制和文件过滤
- 🔐 哈希计算器 - 支持 MD5/SHA1/SHA256 多种算法
- 🔄 文件比较器 - 高效查找重复文件
- 🧹 文件清理器 - 支持删除、硬链接、回收站多种清理方式
- 📊 报告生成器 - 生成 HTML/JSON/CSV 格式报告

#### CLI Features
- 🖥️ 命令行接口 - `dup-finder scan` / `clean` / `report`
- 🎨 彩色输出 - 使用 Rich 库美化终端显示
- 📈 进度条 - 实时显示扫描和哈希计算进度
- 🔧 配置文件 - YAML 格式配置，支持默认路径
- 💡 交互式模式 - 选择性删除重复文件

#### Performance
- ⚡ 多线程哈希计算
- 📊 增量哈希计算
- 🎯 按大小预筛选优化
- 💾 内存高效的数据结构

#### Filtering & Customization
- 📏 文件大小过滤（最小/最大）
- 🔍 文件名模式匹配（包含/排除）
- 📂 目录深度控制
- 🗂️ 正则表达式支持
- 🎨 文件类型过滤

#### Safety Features
- 🛡️ 预览模式（默认启用）
- ❓ 删除前确认
- 🗑️ 回收站支持（send2trash）
- 🔙 备份选项

#### Documentation
- 📚 详细的 README.md
- 📖 代码注释
- 🧪 单元测试
- 💡 使用示例

### Security
- ✅ 输入验证
- ✅ 路径安全检查
- ✅ 权限检查
- ✅ 错误处理

### Compatibility
- ✅ macOS
- ✅ Linux
- ✅ Windows
- ✅ Python 3.8+
- ✅ Python 3.9+
- ✅ Python 3.10+
- ✅ Python 3.11+
- ✅ Python 3.12+

### Dependencies
- click >= 8.0.0
- colorama >= 0.4.4
- tqdm >= 4.62.0
- pyyaml >= 6.0
- rich >= 12.0.0
- send2trash >= 1.8.0 (optional)

## [Unreleased]

### Planned Features
- [ ] GUI 界面
- [ ] 自动定时扫描
- [ ] 云存储集成（S3、Dropbox）
- [ ] 数据库支持（SQLite、PostgreSQL）
- [ ] 实时监控模式
- [ ] 机器学习重复检测
- [ ] 图像相似度检测
- [ ] 插件系统

---

**Note:** Version 1.0.0 represents the first stable release with all core features fully tested and production-ready.
