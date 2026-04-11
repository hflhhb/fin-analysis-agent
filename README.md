# Fin Analysis Agent

上市公司深度调研分析智能体，基于 LangChain Deep Agents 框架构建。

## 功能特性

- **多维度分析**: 财务报表、附注、图谱、管理层讨论、产业链
- **专业子智能体**: 每个分析维度配备专门的分析专家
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

编辑 `.env` 文件，填写你的智谱 API Key：

```
ZHIPU_API_KEY=your_api_key_here
```

### 使用

#### CLI 模式

```bash
# 启动交互式会话
uv run fin-agent interactive

# 分析指定公司
uv run fin-agent analyze 000001

# 启动 API 服务
uv run fin-agent serve
```

#### API 模式

启动服务后，可以通过 HTTP 请求调用：

```bash
# 分析公司
curl -X POST http://localhost:8000/api/v1/analyze \
  -H "Content-Type: application/json" \
  -d '{
    "company_code": "000001",
    "user_id": "user-001",
    "analysis_type": "深度调研报告"
  }'

# 多轮对话
curl -X POST http://localhost:8000/api/v1/chat \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "user-001",
    "message": "分析平安银行的财务状况"
  }'
```

## 项目结构

```
src/
├── agent/              # 智能体核心
│   ├── main_agent.py   # 主智能体
│   └── subagents/      # 子智能体
├── tools/              # 工具函数
├── api/                # API 服务
├── config/             # 配置管理
└── cli/                # 命令行接口
```

## 扩展开发

### 添加新的分析工具

在 `src/tools/` 目录下创建新的工具文件：

```python
from langchain_core.tools import tool

@tool
def my_new_tool(param: str) -> str:
    """工具描述。"""
    return f"结果: {param}"
```

然后在 `src/tools/__init__.py` 中注册。

### 添加新的子智能体

在 `src/agent/subagents/` 目录下创建新的子智能体配置：

```python
def create_my_subagent(llm) -> Dict[str, Any]:
    return {
        "name": "my-subagent",
        "description": "子智能体描述",
        "system_prompt": "系统提示词",
        "tools": [...],
    }
```

## License

MIT
