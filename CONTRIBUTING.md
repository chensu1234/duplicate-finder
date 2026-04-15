# Contributing to Duplicate Finder

感谢您对 Duplicate Finder 项目的关注！我们欢迎任何形式的贡献。

## 如何贡献

### 报告问题

如果您发现了 bug 或有功能建议：

1. 检查 [Issues](https://github.com/yourusername/duplicate-finder/issues) 确保问题尚未被报告
2. 创建新的 Issue，详细描述：
   - 问题的复现步骤
   - 预期行为 vs 实际行为
   - 环境信息（操作系统、Python 版本等）
   - 错误日志或截图

### 提交代码

#### 开发环境设置

```bash
# Fork 并克隆仓库
git clone https://github.com/your-username/duplicate-finder.git
cd duplicate-finder

# 创建虚拟环境
python -m venv venv
source venv/bin/activate  # Linux/macOS
# 或
venv\Scripts\activate  # Windows

# 安装开发依赖
pip install -e .[dev]
```

#### 代码规范

- 遵循 PEP 8 代码风格
- 使用类型注解
- 添加详细的文档字符串
- 编写单元测试

```bash
# 代码格式化
black dup_finder/ tests/ --line-length 100

# 代码检查
flake8 dup_finder/ tests/

# 类型检查
mypy dup_finder/
```

#### 运行测试

```bash
# 运行所有测试
pytest

# 运行特定测试
pytest tests/test_scanner.py

# 运行测试并生成覆盖率报告
pytest --cov=dup_finder --cov-report=html
```

#### 提交流程

1. 创建功能分支：`git checkout -b feature/your-feature`
2. 编写代码和测试
3. 确保测试通过：`pytest`
4. 提交代码：`git commit -m 'Add some feature'`
5. 推送到分支：`git push origin feature/your-feature`
6. 创建 Pull Request

#### Pull Request 指南

- 描述您的更改和动机
- 关联相关的 Issue
- 确保 CI 检查通过
- 请求至少一位维护者审核

### 文档改进

我们欢迎文档改进：

- 修正错误或不清晰的地方
- 添加使用示例
- 翻译文档
- 改进代码注释

## 开发指南

### 项目结构

```
duplicate-finder/
├── dup_finder/         # 核心代码
│   ├── scanner.py      # 文件扫描
│   ├── hasher.py       # 哈希计算
│   ├── comparator.py   # 文件比较
│   ├── cleaner.py      # 文件清理
│   ├── reporter.py     # 报告生成
│   ├── config.py       # 配置管理
│   └── utils.py        # 工具函数
├── tests/              # 单元测试
├── examples/           # 使用示例
└── docs/               # 文档
```

### 添加新功能

1. 在 `dup_finder/` 中添加新模块或扩展现有模块
2. 添加对应的单元测试到 `tests/`
3. 更新 `README.md` 和文档
4. 运行测试确保没有破坏现有功能

### 测试要求

- 新功能必须包含单元测试
- 测试覆盖率应保持或提高
- 所有测试必须通过

## 行为准则

### 我们的承诺

为营造开放和友好的环境，我们承诺：
- 尊重不同的观点和经验
- 优雅地接受建设性批评
- 关注对社区最有利的事情
- 对其他社区成员表示同理心

### 不可接受的行为

- 使用性化的语言或图像
- 恶意评论或人身攻击
- 骚扰
- 未经许可发布他人私人信息
- 其他不专业或不恰当的行为

## 获取帮助

- 查看 [文档](README.md)
- 在 [Discussions](https://github.com/yourusername/duplicate-finder/discussions) 提问
- 加入我们的社区（如有）

## 许可证

通过贡献代码，您同意您的贡献将在 MIT 许可证下发布。

---

再次感谢您的贡献！🎉
