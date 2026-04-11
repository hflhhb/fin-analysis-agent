# Universal Agent

通用智能体框架，基于 Deep Agents SDK 构建，支持多智能体协作和动态技能加载。

## 功能特性

- **多智能体协作**: 5个专业子智能体协作完成复杂分析任务
- **Deep Agents SDK**: 使用 LangChain 官方的 Deep Agents 框架
- **动态技能加载**: 根据用户问题自动判断并加载相关技能
- **任务规划**: 内置 `write_todos` 工具，支持复杂任务分解
- **文件系统**: 内置文件读写工具，支持上下文管理
- **双模式部署**: CLI 命令行 + Web API 服务

## 子智能体

| 子智能体 | 功能 | 工具数 |
|---------|------|-------|
| financial-statement | 财务报表分析（资产负债表、利润表、现金流量表） | 4 |
| notes-analysis | 财务附注分析（会计政策、关联交易、或有事项） | 2 |
| knowledge-graph | 企业图谱分析（股权结构、公司关系） | 2 |
| management-discussion | 管理层讨论分析（MD&A、风险因素） | 2 |
| industry-chain | 产业链分析（上下游、竞争对手） | 3 |

## 工作流程

当用户请求深度调研报告时：

```
用户请求
    │
    ▼
主智能体 (规划任务)
    │
    ├─► task: financial-statement (财务分析)
    │
    ├─► task: notes-analysis (附注分析)
    │
    ├─► task: knowledge-graph (图谱分析)
    │
    ├─► task: management-discussion (管理层分析)
    │
    ├─► task: industry-chain (产业链分析)
    │
    ▼
聚合结果 → 生成报告
```

## 快速开始

### 安装

```bash
uv sync
```

### 配置

```bash
cp .env.example .env
# 编辑 .env，填写 ZHIPU_API_KEY
```

### 使用

#### CLI 模式

```bash
# 交互式会话
uv run universal-agent interactive

# 分析指定公司
uv run universal-agent analyze 000001

# 指定分析维度
uv run universal-agent analyze 000001 --dims financial,notes

# 查看子智能体
uv run universal-agent subagents

# 启动 API 服务
uv run universal-agent serve
```

#### API 模式

```bash
# 列出子智能体
curl http://localhost:8000/api/v1/subagents

# 分析公司
curl -X POST http://localhost:8000/api/v1/analyze \
  -H "Content-Type: application/json" \
  -d '{
    "company_code": "000001",
    "user_id": "user-001",
    "dimensions": "financial,notes,graph"
  }'

# 对话
curl -X POST http://localhost:8000/api/v1/chat \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "user-001",
    "message": "分析平安银行的财务状况"
  }'
```

## 项目结构

```
├── src/
│   ├── agent/
│   │   ├── main_agent.py    # 主智能体配置
│   │   └── subagents.py     # 子智能体定义
│   ├── tools/
│   │   └── data_tools.py    # 数据获取工具
│   ├── api/                 # FastAPI 服务
│   ├── cli/                 # 命令行接口
│   └── config/              # 配置管理
├── skills/                  # 技能目录
│   ├── financial-analysis/
│   ├── report-writing/
│   ├── data-analysis/
│   └── code-assistant/
└── tests/
```

## 扩展开发

### 添加新数据工具

```python
# src/tools/data_tools.py
@tool
def get_new_data(company_code: str) -> str:
    """获取新数据。"""
    # 对接实际数据源
    return f"数据: {company_code}"
```

### 添加新子智能体

```python
# src/agent/subagents.py
NEW_SUBAGENT = {
    "name": "new-analyst",
    "description": "新分析专家...",
    "system_prompt": "你是一个...",
    "tools": [get_new_data],
}
```

## License

MIT
