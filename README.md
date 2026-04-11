# Universal Agent

通用智能体框架，基于 Deep Agents SDK 构建，支持动态技能加载。

## 功能特性

- **Deep Agents SDK**: 使用 LangChain 官方的 Deep Agents 框架
- **动态技能加载**: 根据用户问题自动判断并加载相关技能
- **任务规划**: 内置 `write_todos` 工具，支持复杂任务分解
- **文件系统**: 内置文件读写工具，支持上下文管理
- **子智能体**: 内置 `task` 工具，支持委派任务给专业子智能体
- **用户会话管理**: 支持多用户、多会话独立运行
- **双模式部署**: CLI 命令行 + Web API 服务

## 快速开始

### 安装

```bash
# 使用 uv 安装依赖
uv sync

# 或使用 pip
pip install -e .
```

### 配置

复制环境变量模板并填写配置：

```bash
cp .env.example .env
```

编辑 `.env` 文件，填写你的 API Key：

```
ZHIPU_API_KEY=your_api_key_here
```

### 使用

#### CLI 模式

```bash
# 启动交互式会话
uv run universal-agent interactive

# 查看可用技能
uv run universal-agent skills

# 直接提问
uv run universal-agent ask "什么是杜邦分析？"

# 启动 API 服务
uv run universal-agent serve
```

#### API 模式

启动服务后，可以通过 HTTP 请求调用：

```bash
# 查看可用技能
curl http://localhost:8000/api/v1/skills

# 多轮对话
curl -X POST http://localhost:8000/api/v1/chat \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "user-001",
    "message": "请帮我分析一家公司的财务报表"
  }'
```

## 项目结构

```
├── src/
│   ├── agent/              # 智能体核心
│   │   └── main_agent.py   # Deep Agents 配置
│   ├── tools/              # 自定义工具（可选）
│   ├── api/                # API 服务
│   ├── cli/                # 命令行接口
│   └── config/             # 配置管理
├── skills/                 # 技能目录
│   ├── financial-analysis/ # 财务分析技能
│   ├── report-writing/     # 报告撰写技能
│   ├── data-analysis/      # 数据分析技能
│   └── code-assistant/     # 代码辅助技能
└── tests/                  # 测试文件
```

## 技能系统

技能是智能体的专业能力模块，通过 SKILL.md 文件定义：

```markdown
---
name: my-skill
description: 技能描述，帮助智能体判断何时使用
---

# 技能内容
...
```

Deep Agents 会自动发现技能目录中的技能，并根据 `description` 判断何时加载。

### 创建新技能

1. 在 `skills/` 目录下创建新文件夹
2. 添加 `SKILL.md` 文件
3. 编写技能内容

## Deep Agents 内置能力

Deep Agents SDK 提供以下内置工具：

- `write_todos`: 任务规划和跟踪
- `ls`, `read_file`, `write_file`, `edit_file`, `glob`, `grep`: 文件操作
- `task`: 委派任务给子智能体

## 扩展开发

### 添加自定义工具

```python
from langchain_core.tools import tool

@tool
def my_tool(param: str) -> str:
    """工具描述。"""
    return f"结果: {param}"

# 在创建 agent 时传入
agent = create_universal_agent(
    user_id="user-001",
    tools=[my_tool],
)
```

## License

MIT
