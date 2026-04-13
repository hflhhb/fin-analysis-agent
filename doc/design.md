# Universal Agent 详细设计文档

## 1. 项目概述

### 1.1 项目背景

Universal Agent 是一个基于 Deep Agents SDK 构建的通用智能体框架，专注于上市公司多维度分析。系统采用多智能体协作架构，支持动态技能加载，能够根据用户需求灵活调用专业子智能体完成复杂分析任务。

### 1.2 核心能力

| 能力 | 描述 |
|------|------|
| 企业信息查询 | 查询上市公司基本信息、工商信息、股权结构等 |
| 企业商机分析 | 分析企业商业机会、市场前景、竞争优势 |
| 财务分析 | 分析财务报表、计算财务指标、识别财务风险 |
| 深度调研报告 | 生成多维度综合分析报告，包含财务、附注、图谱、管理层、产业链等维度 |

### 1.3 技术栈

- **框架**: Deep Agents SDK (基于 LangGraph)
- **LLM**: 智谱 GLM-5 (OpenAI 兼容 API)
- **API**: FastAPI
- **CLI**: Typer + Rich
- **包管理**: uv

---

## 2. 系统架构

### 2.1 整体架构图

```
┌─────────────────────────────────────────────────────────────────┐
│                        用户交互层                                │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐          │
│  │   CLI 接口   │  │   API 接口   │  │  流式输出    │          │
│  │  (Typer)     │  │  (FastAPI)   │  │  (SSE)       │          │
│  └──────────────┘  └──────────────┘  └──────────────┘          │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                      主智能体 (Main Agent)                       │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │                    Deep Agents SDK                       │   │
│  │  ┌─────────────┐ ┌─────────────┐ ┌─────────────┐       │   │
│  │  │ TodoList    │ │ Filesystem  │ │ SubAgent    │       │   │
│  │  │ Middleware  │ │ Middleware  │ │ Middleware  │       │   │
│  │  └─────────────┘ └─────────────┘ └─────────────┘       │   │
│  │  ┌─────────────┐ ┌─────────────┐ ┌─────────────┐       │   │
│  │  │ Skills      │ │ Memory      │ │ HITL        │       │   │
│  │  │ Middleware  │ │ Middleware  │ │ Middleware  │       │   │
│  │  └─────────────┘ └─────────────┘ └─────────────┘       │   │
│  └─────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────┘
                              │
          ┌───────────────────┼───────────────────┐
          ▼                   ▼                   ▼
┌─────────────────┐ ┌─────────────────┐ ┌─────────────────┐
│    技能系统     │ │   子智能体系统   │ │    工具系统     │
│   (Skills)      │ │  (Subagents)    │ │    (Tools)      │
└─────────────────┘ └─────────────────┘ └─────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                        数据层 (Data Layer)                       │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐          │
│  │  Checkpointer│  │    Store     │  │  Filesystem  │          │
│  │  (会话状态)  │  │  (长期记忆)  │  │  (文件存储)  │          │
│  └──────────────┘  └──────────────┘  └──────────────┘          │
└─────────────────────────────────────────────────────────────────┘
```

### 2.2 目录结构

```
fin-analysis-agent/
├── src/
│   ├── agent/                    # 智能体核心
│   │   ├── __init__.py          # 导出接口
│   │   ├── main_agent.py        # 主智能体实现
│   │   └── subagents.py         # 子智能体配置
│   ├── api/                      # API 服务
│   │   ├── __init__.py
│   │   └── main.py              # FastAPI 应用
│   ├── cli/                      # 命令行接口
│   │   ├── __init__.py
│   │   └── main.py              # CLI 命令定义
│   ├── config/                   # 配置管理
│   │   ├── __init__.py
│   │   └── settings.py          # Pydantic 配置
│   ├── tools/                    # 工具定义
│   │   ├── __init__.py
│   │   └── data_tools.py        # 数据获取工具
│   └── utils/                    # 工具函数
│       ├── __init__.py
│       ├── constants.py         # 常量和辅助函数
│       ├── logger.py            # 日志配置
│       └── model.py             # 模型单例
├── skills/                       # 技能目录
│   ├── financial-analysis/      # 财务分析技能
│   ├── financial-research/      # 深度调研技能
│   ├── report-writing/          # 报告撰写技能
│   ├── data-analysis/           # 数据分析技能
│   └── code-assistant/          # 代码助手技能
├── doc/                          # 文档
├── pyproject.toml               # 项目配置
└── README.md
```

---

## 3. 核心模块设计

### 3.1 主智能体 (Main Agent)

**文件**: `src/agent/main_agent.py`

主智能体是系统的核心入口，负责：
- 初始化 Deep Agents 框架
- 加载子智能体配置
- 配置技能目录
- 提供流式/非流式调用接口

#### 3.1.1 核心函数

```python
def create_universal_agent(
    user_id: str,                    # 用户标识
    user_name: Optional[str],        # 用户名称
    tools: Optional[List],           # 自定义工具
    skills_dirs: Optional[List[str]],# 技能目录
    checkpointer: InMemorySaver,     # 会话持久化
    store: InMemoryStore,            # 长期记忆存储
    subagents: Optional[List],       # 子智能体配置
    enable_skills: bool,             # 是否启用技能
) -> CompiledDeepAgent
```

#### 3.1.2 System Prompt 设计

主智能体的 System Prompt 保持简洁，只包含通用指导：

```
你是一个专业的智能助手，可以帮助用户完成各种企业分析任务。

## 核心能力
1. 企业信息查询
2. 企业商机分析
3. 财务分析
4. 深度调研报告

## 工作方式
- 根据用户需求，调用相应的工具完成任务
- 使用 write_todos 规划和跟踪复杂任务进度
- 使用 task 工具委派专业任务给子智能体
- 复杂任务可加载专业技能获取详细指导
```

#### 3.1.3 流式输出处理

系统实现了完善的流式输出机制，支持处理 UTF-8 编码问题：

```python
def _sanitize_text(text: str) -> str:
    """处理 UTF-8 代理字符编码问题"""
    return text.encode('utf-8', errors='surrogatepass').decode('utf-8', errors='replace')

def stream_agent_response(agent, message: str, thread_id: str):
    """流式输出生成器"""
    for chunk in agent.stream(...):
        if chunk["type"] == "messages":
            yield {"type": "token", "content": ...}
        elif chunk["type"] == "updates":
            yield {"type": "update", "node": ..., "data": ...}
```

### 3.2 子智能体系统 (Subagents)

**文件**: `src/agent/subagents.py`

子智能体是主智能体的专业助手，各自负责特定领域的分析任务。

#### 3.2.1 子智能体列表

| 名称 | 职责 | 工具数 |
|------|------|--------|
| financial-statement | 财务报表分析 | 4 |
| notes-analysis | 财务附注分析 | 2 |
| knowledge-graph | 企业图谱分析 | 2 |
| management-discussion | 管理层讨论分析 | 2 |
| industry-chain | 产业链分析 | 3 |

#### 3.2.2 子智能体配置结构

```python
SUBAGENT_CONFIG = {
    "name": "financial-statement",
    "description": "财务报表分析专家...",
    "system_prompt": """你是一个财务报表分析专家...
    
    ## 核心职责
    - 分析资产负债表...
    
    ## 工作流程
    1. 使用 get_balance_sheet...
    """,
    "tools": [get_balance_sheet, get_income_statement, ...]
}
```

#### 3.2.3 子智能体调用流程

```
主智能体
    │
    │ task(agent="financial-statement", instruction="分析平安银行财务报表")
    ▼
SubAgentMiddleware
    │
    │ 创建独立上下文的子智能体实例
    ▼
子智能体执行
    │
    │ 调用工具: get_balance_sheet, get_income_statement...
    ▼
返回分析报告
    │
    ▼
主智能体聚合结果
```

### 3.3 技能系统 (Skills)

技能系统采用**渐进式加载**设计，只在需要时加载专业技能指导。

#### 3.3.1 技能目录结构

```
skills/
└── skill-name/
    └── SKILL.md          # 必需: 技能定义文件
```

#### 3.3.2 SKILL.md 格式

```markdown
---
name: skill-name
description: 技能描述（用于智能体判断何时使用）
---

# 技能标题

## 概述
技能的简要说明

## 何时使用
触发条件列表

## 详细指导
具体的执行步骤和方法
```

#### 3.3.3 当前可用技能

| 技能 | 描述 | 用途 |
|------|------|------|
| financial-analysis | 财务分析专业技能 | 财务比率计算、杜邦分析等 |
| financial-research | 深度调研报告 | 多维度综合分析报告生成 |
| report-writing | 专业报告撰写 | 各类专业报告的结构和写作指导 |
| data-analysis | 数据分析 | 数据处理和分析方法论 |
| code-assistant | 代码助手 | 编程辅助 |

### 3.4 工具系统 (Tools)

**文件**: `src/tools/data_tools.py`

工具是智能体与外部数据交互的桥梁，使用 LangChain 的 `@tool` 装饰器定义。

#### 3.4.1 工具分类

```
工具系统
├── 公司信息工具 (3个)
│   ├── search_company      # 搜索公司
│   ├── get_company_info    # 获取公司信息
│   └── get_report_list     # 获取报告列表
├── 财务报表工具 (4个)
│   ├── get_balance_sheet      # 资产负债表
│   ├── get_income_statement   # 利润表
│   ├── get_cash_flow_statement # 现金流量表
│   └── get_financial_ratios   # 财务比率
├── 财务附注工具 (2个)
│   ├── get_financial_notes           # 财务附注
│   └── get_related_party_transactions # 关联交易
├── 知识图谱工具 (2个)
│   ├── get_equity_structure   # 股权结构
│   └── get_company_relations  # 公司关系
├── 管理层讨论工具 (2个)
│   ├── get_mda_content    # MD&A内容
│   └── get_risk_factors   # 风险因素
└── 产业链工具 (3个)
    ├── get_industry_position   # 产业链位置
    ├── get_upstream_downstream # 上下游关系
    └── get_competitors         # 竞争对手
```

#### 3.4.2 工具定义示例

```python
@tool
def get_balance_sheet(company_code: str, period: str) -> str:
    """
    获取资产负债表数据。

    Args:
        company_code: 上市公司代码
        period: 报告期，如 "2024Q3", "2024年报"

    Returns:
        资产负债表数据（JSON格式）
    """
    # TODO: 对接实际数据源 API
    return f"""资产负债表 [{company_code}] {period}:..."""
```

#### 3.4.3 工具集合函数

```python
def get_company_tools() -> List[Tool]: ...
def get_financial_statement_tools() -> List[Tool]: ...
def get_notes_tools() -> List[Tool]: ...
def get_graph_tools() -> List[Tool]: ...
def get_management_tools() -> List[Tool]: ...
def get_industry_tools() -> List[Tool]: ...
def get_all_data_tools() -> List[Tool]: ...
```

---

## 4. 数据流设计

### 4.1 用户请求处理流程

```
用户输入
    │
    ▼
┌─────────────────┐
│ CLI / API 接口  │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ 创建/获取会话   │ thread_id = "{user_id}-session-{n}"
│ (Checkpointer)  │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ 主智能体处理    │
└────────┬────────┘
         │
    ┌────┴────┐
    │ 判断需求 │
    └────┬────┘
         │
    ┌────┴────┬─────────────┬─────────────┐
    ▼         ▼             ▼             ▼
┌───────┐ ┌───────┐   ┌───────────┐ ┌───────────┐
│直接调用│ │加载技能│   │委派子智能体│ │写入文件   │
│工具   │ │       │   │           │ │           │
└───┬───┘ └───┬───┘   └─────┬─────┘ └─────┬─────┘
    │         │             │             │
    └────┬────┴─────────────┴─────────────┘
         │
         ▼
┌─────────────────┐
│ 聚合结果        │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ 流式/非流式返回 │
└─────────────────┘
```

### 4.2 深度调研报告生成流程

```
用户: "生成平安银行的深度调研报告"
         │
         ▼
┌─────────────────────────────────────────┐
│ 主智能体加载 financial-research 技能     │
└────────────────────┬────────────────────┘
                     │
         ┌───────────┴───────────┐
         │  write_todos 规划任务  │
         └───────────┬───────────┘
                     │
         ┌───────────┴───────────┐
         │ 获取公司基本信息        │
         │ search_company         │
         │ get_company_info       │
         └───────────┬───────────┘
                     │
    ┌────────────────┼────────────────┐
    ▼                ▼                ▼
┌────────┐      ┌────────┐      ┌────────┐
│task:   │      │task:   │      │task:   │
│financial│     │notes-  │      │knowledge│
│statement│     │analysis│      │-graph  │
└───┬────┘      └───┬────┘      └───┬────┘
    │               │               │
    └───────────────┼───────────────┘
                    ▼
         ┌─────────────────┐
         │ 并行执行其他任务  │
         │ management       │
         │ industry-chain   │
         └────────┬────────┘
                  │
         ┌────────┴────────┐
         │ 聚合分析结果     │
         └────────┬────────┘
                  │
         ┌────────┴────────┐
         │ 生成最终报告     │
         └─────────────────┘
```

---

## 5. API 设计

### 5.1 REST API 端点

**文件**: `src/api/main.py`

| 方法 | 端点 | 描述 |
|------|------|------|
| GET | `/` | 服务状态 |
| GET | `/health` | 健康检查 |
| GET | `/api/v1/skills` | 列出可用技能 |
| GET | `/api/v1/subagents` | 列出可用子智能体 |
| POST | `/api/v1/chat` | 对话（非流式） |
| POST | `/api/v1/chat/stream` | 对话（流式 SSE） |
| POST | `/api/v1/analyze` | 分析公司（非流式） |
| POST | `/api/v1/analyze/stream` | 分析公司（流式 SSE） |
| GET | `/api/v1/sessions/{thread_id}/history` | 获取会话历史 |

### 5.2 请求/响应模型

```python
# 对话请求
class ChatRequest(BaseModel):
    user_id: str
    user_name: Optional[str] = None
    session_id: Optional[str] = None
    message: str

# 对话响应
class ChatResponse(BaseModel):
    status: str
    thread_id: str
    response: str

# 分析请求
class AnalyzeRequest(BaseModel):
    company_code: str
    user_id: str
    user_name: Optional[str] = None
    dimensions: Optional[str] = None  # "financial,notes,graph,management,industry"
```

### 5.3 流式输出格式

使用 Server-Sent Events (SSE) 格式：

```
data: {"type": "token", "content": "文本片段", "node": "agent"}

data: {"type": "update", "node": "financial-statement", "data": {...}}

data: {"type": "done", "message": "完整响应"}

data: {"type": "error", "message": "错误信息"}
```

---

## 6. CLI 设计

**文件**: `src/cli/main.py`

### 6.1 命令列表

```bash
# 启动交互式会话
uv run universal-agent interactive [--user USER_ID] [--name USER_NAME] [--debug]

# 分析指定公司
uv run universal-agent analyze COMPANY_CODE [--user USER_ID] [--dims DIMENSIONS]

# 列出技能
uv run universal-agent skills

# 列出子智能体
uv run universal-agent subagents

# 启动 API 服务
uv run universal-agent serve [--host HOST] [--port PORT] [--reload]
```

### 6.2 交互式命令

在交互式会话中：

| 命令 | 描述 |
|------|------|
| `help` | 显示帮助信息 |
| `skills` | 列出可用技能 |
| `subagents` | 列出可用子智能体 |
| `clear` | 清除会话历史，开始新对话 |
| `quit` / `exit` | 退出程序 |

---

## 7. 配置管理

**文件**: `src/config/settings.py`

### 7.1 环境变量

| 变量 | 描述 | 默认值 |
|------|------|--------|
| `ZHIPU_API_KEY` | 智谱 API 密钥 | 必填 |
| `ZHIPU_API_BASE` | API 基础 URL | `https://open.bigmodel.cn/api/paas/v4/` |
| `ZHIPU_MODEL` | 模型名称 | `glm-5` |
| `DATABASE_URL` | 数据库 URL | 可选 |
| `REPORTS_DIR` | 报告存储目录 | `./reports` |
| `TEMP_DIR` | 临时文件目录 | `./temp` |
| `API_HOST` | API 服务地址 | `0.0.0.0` |
| `API_PORT` | API 服务端口 | `8000` |

### 7.2 配置类

```python
class Settings(BaseSettings):
    zhipu_api_key: str = ""
    zhipu_api_base: str = "https://open.bigmodel.cn/api/paas/v4/"
    zhipu_model: str = "glm-5"
    database_url: Optional[str] = None
    reports_dir: str = "./reports"
    temp_dir: str = "./temp"
    enable_skills: bool = False
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    api_debug: bool = False
```

### 7.3 .env 文件示例

```env
ZHIPU_API_KEY=your_api_key_here
ZHIPU_MODEL=glm-5
API_PORT=8000
```

---

## 8. 部署指南

### 8.1 本地开发

```bash
# 克隆项目
git clone <repository_url>
cd fin-analysis-agent

# 安装依赖
uv sync

# 配置环境变量
cp .env.example .env
# 编辑 .env 文件，设置 ZHIPU_API_KEY

# 启动交互式会话
uv run universal-agent interactive

# 启动 API 服务
uv run universal-agent serve --reload
```

### 8.2 Docker 部署 (推荐)

```dockerfile
FROM python:3.11-slim

WORKDIR /app

# 安装 uv
RUN pip install uv

# 复制项目文件
COPY pyproject.toml uv.lock ./
COPY src ./src
COPY skills ./skills

# 安装依赖
RUN uv sync --frozen

# 暴露端口
EXPOSE 8000

# 启动服务
CMD ["uv", "run", "universal-agent", "serve", "--host", "0.0.0.0", "--port", "8000"]
```

```bash
# 构建镜像
docker build -t universal-agent .

# 运行容器
docker run -d \
  -p 8000:8000 \
  -e ZHIPU_API_KEY=your_api_key \
  -v $(pwd)/reports:/app/reports \
  universal-agent
```

### 8.3 生产环境建议

1. **持久化存储**: 使用 PostgresSaver 替代 InMemorySaver
2. **会话管理**: 使用 Redis 存储会话状态
3. **日志监控**: 集成日志收集和监控系统
4. **负载均衡**: 使用 Nginx 或云负载均衡器
5. **API 限流**: 添加请求速率限制

---

## 9. 扩展指南

### 9.1 添加新工具

1. 在 `src/tools/data_tools.py` 中定义工具：

```python
@tool
def new_tool(param: str) -> str:
    """工具描述"""
    return "结果"
```

2. 在相应的工具集合函数中添加：

```python
def get_company_tools():
    return [search_company, get_company_info, new_tool]
```

### 9.2 添加新子智能体

1. 在 `src/agent/subagents.py` 中定义配置：

```python
NEW_SUBAGENT = {
    "name": "new-subagent",
    "description": "子智能体描述",
    "system_prompt": """详细指导...""",
    "tools": [tool1, tool2]
}
```

2. 添加到 `get_all_subagents()` 函数

### 9.3 添加新技能

1. 创建目录：`skills/new-skill/`
2. 创建文件：`skills/new-skill/SKILL.md`

```markdown
---
name: new-skill
description: 技能描述
---

# 新技能

## 何时使用
...

## 详细指导
...
```

---

## 10. 注意事项

### 10.1 编码处理

系统实现了 UTF-8 代理字符的处理，防止编码错误：

```python
def _sanitize_text(text: str) -> str:
    return text.encode('utf-8', errors='surrogatepass').decode('utf-8', errors='replace')
```

如果遇到编码错误，使用 `clear` 命令清除会话历史。

### 10.2 会话管理

- 每个 `thread_id` 对应独立的会话状态
- 使用 `clear` 命令创建新会话
- InMemorySaver 在服务重启后状态丢失

### 10.3 技能加载

- 技能按需加载，不会增加初始上下文
- SKILL.md 必须包含 YAML frontmatter
- description 字段用于智能体判断何时使用

---

## 附录

### A. Deep Agents 内置工具

| 工具 | 描述 |
|------|------|
| `write_todos` | 任务规划和跟踪 |
| `ls` | 列出目录内容 |
| `read_file` | 读取文件 |
| `write_file` | 写入文件 |
| `edit_file` | 编辑文件 |
| `glob` | 文件模式匹配 |
| `grep` | 内容搜索 |
| `task` | 子智能体委派 |

### B. 参考链接

- [Deep Agents 文档](https://docs.langchain.com/oss/python/deepagents/overview/)
- [LangGraph 文档](https://langchain-ai.github.io/langgraph/)
- [智谱 AI 开放平台](https://open.bigmodel.cn/)
