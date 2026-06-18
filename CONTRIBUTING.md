# 贡献指南

感谢您对多Agent协作系统的关注！我们非常欢迎各种形式的贡献，包括但不限于代码改进、功能扩展、文档完善、Bug修复等。

## 如何贡献

### 1. Fork 项目

首先，Fork 这个仓库到您的GitHub账户。

### 2. Clone 您的 Fork

```bash
git clone https://github.com/your-username/collab-system.git
cd collab-system
```

### 3. 创建分支

请基于 `main` 分支创建您的功能分支：

```bash
git checkout -b feature/your-feature-name
# 或者
git checkout -b fix/your-bug-fix
```

分支命名规范：
- `feature/` - 新功能
- `fix/` - Bug修复
- `docs/` - 文档更新
- `refactor/` - 代码重构
- `test/` - 测试相关

### 4. 进行开发

在开发过程中，请遵循以下原则：

#### 代码规范

- **Python代码**：遵循 PEP 8 规范
- **JavaScript代码**：遵循 ESLint 默认规范
- **HTML/CSS**：保持简洁，使用有意义的类名和ID
- **JSON文件**：确保格式正确，可以使用在线JSON验证工具

#### 提交信息规范

请使用清晰的提交信息，格式如下：

```
<type>: <subject>

<body>

<footer>
```

其中：
- `<type>`: `feat`, `fix`, `docs`, `style`, `refactor`, `test`, `chore`
- `<subject>`: 简短描述（不超过50个字符）
- `<body>`: 详细说明（可选）
- `<footer>`: 相关Issue编号（可选）

示例：
```
feat: 添加GitHub Actions CI/CD工作流

- 添加Python测试工作流
- 添加代码质量检查
- 配置自动化部署

Closes #123
```

### 5. 运行测试

在提交之前，请确保：

```bash
# 验证Python代码语法
python -m py_compile setup_collab.py
python -m py_compile monitor_and_update.py

# 验证JSON文件
python -c "import json; json.load(open('.collab/teams.json'))"
python -c "import json; json.load(open('.collab/mcp-registry.json'))"
```

### 6. 提交Pull Request

1. 将您的更改推送到Fork的仓库：
   ```bash
   git push origin feature/your-feature-name
   ```

2. 在GitHub上创建Pull Request

3. 填写PR模板，描述：
   - 这个改动解决了什么问题？
   - 主要的改动是什么？
   - 相关的测试或文档更新
   - 任何需要reviewer注意的事项

## 贡献类型

### 🐛 Bug修复

- 在提交信息中包含 `fix:` 前缀
- 在PR描述中详细说明Bug及其修复方法
- 如果可能，添加测试用例防止回归

### ✨ 新功能

- 在提交信息中包含 `feat:` 前缀
- 更新相关文档
- 提供使用示例
- 如果可能，添加测试

### 📚 文档改进

- 在提交信息中包含 `docs:` 前缀
- 确保文档清晰、准确、易于理解
- 检查示例代码可运行

### 🔄 代码重构

- 在提交信息中包含 `refactor:` 前缀
- 确保重构不改变现有功能
- 添加测试确保重构正确性

## 开发环境设置

### Python环境

```bash
# 创建虚拟环境（可选）
python -m venv venv
source venv/bin/activate  # Linux/Mac
# 或
.\venv\Scripts\activate   # Windows

# 安装依赖（如果需要）
pip install -r requirements.txt  # 如果有requirements文件
```

### 测试Dashboard

```bash
# 初始化协作系统
python setup_collab.py

# 启动监测
python monitor_and_update.py

# 在浏览器中打开
# Windows
start .collab/dashboard.html
# 或直接双击 .collab/dashboard.html 文件
```

## Issue报告指南

在报告Bug时，请包含：

1. **问题描述**：清晰描述问题
2. **复现步骤**：如何复现这个问题
3. **预期行为**：您期望的行为
4. **实际行为**：实际发生的行为
5. **环境信息**：
   - 操作系统
   - Python版本
   - 相关配置

## 响应时间

- 我们会尽快响应您的PR和Issue
- 请耐心等待review，不要重复提交相同的PR
- 对于重大改动，建议先创建Issue讨论

## 行为准则

- 尊重所有参与者
- 使用友好、包容的语言
- 专注于提供建设性的反馈
- 理解不同的观点和经验

## 许可

通过贡献代码，您同意将您的作品按照项目的 MIT 许可证发布。

## 联系方式

- GitHub Issues：https://github.com/your-username/collab-system/issues
- 邮箱：your.email@example.com

---

再次感谢您的贡献！ 🙏
