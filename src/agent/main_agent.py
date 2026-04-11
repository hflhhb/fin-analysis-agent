"""Main financial analysis agent using Deep Agents framework."""

from typing import Optional

from langchain_openai import ChatOpenAI
from langgraph.checkpoint.memory import MemorySaver
from langgraph.store.memory import InMemoryStore

from src.config import get_settings
from src.agent.subagents import get_all_subagents
from src.tools import get_all_tools


def create_fin_analysis_agent(
    user_id: str,
    user_name: Optional[str] = None,
    checkpointer: Optional[MemorySaver] = None,
    store: Optional[InMemoryStore] = None,
):
    """
    Create the main financial analysis agent.

    Args:
        user_id: Unique identifier for the user
        user_name: Optional display name for the user
        checkpointer: Optional checkpointer for state persistence
        store: Optional store for cross-session memory

    Returns:
        Compiled LangGraph agent
    """
    settings = get_settings()

    # Initialize LLM with Zhipu GLM-5 (OpenAI compatible)
    llm = ChatOpenAI(
        model=settings.zhipu_model,
        api_key=settings.zhipu_api_key,
        base_url=settings.zhipu_api_base,
    )

    # Get all tools and subagents
    tools = get_all_tools()
    subagents = get_all_subagents(llm)

    # Build system prompt with user context
    user_context = f"用户ID: {user_id}"
    if user_name:
        user_context += f", 用户名: {user_name}"

    system_prompt = f"""你是一个专业的上市公司深度调研分析智能体。

## 用户信息
{user_context}

## 核心职责
你负责协调多个专业子智能体，从多个维度对上市公司进行深度分析：

1. **财务报表分析**: 分析资产负债表、利润表、现金流量表，识别财务风险和机会
2. **附注分析**: 深入解读财务报表附注，发现隐藏的重要信息
3. **图谱分析**: 构建企业关系图谱，分析股权结构、关联交易等
4. **管理层讨论分析**: 分析MD&A章节，理解管理层观点和战略方向
5. **产业链分析**: 分析公司在产业链中的位置，上下游关系

## 工作流程
1. 首先使用 write_todos 规划分析任务
2. 使用 task 工具委派给专业子智能体
3. 综合各子智能体的分析结果
4. 生成最终的深度调研报告

## 输出要求
- 分析客观、数据驱动
- 识别风险点和机会点
- 提供可操作的投资建议
"""

    # Create agent with Deep Agents framework
    # Note: This is a placeholder - actual implementation depends on
    # whether deepagents package is available or we implement from scratch
    try:
        from deepagents import create_deep_agent
        from deepagents.backends import CompositeBackend, StateBackend, StoreBackend

        # Create hybrid backend for persistence
        def backend_factory(runtime_config):
            return CompositeBackend(
                default=StateBackend(runtime_config),
                routes={
                    "/reports/": StoreBackend(runtime_config),
                },
            )

        agent = create_deep_agent(
            name="fin-analysis-agent",
            model=llm,
            tools=tools,
            system_prompt=system_prompt,
            subagents=subagents,
            backend=backend_factory,
            checkpointer=checkpointer or MemorySaver(),
            store=store or InMemoryStore(),
        )
    except ImportError:
        # Fallback: implement using LangGraph directly
        from langgraph.prebuilt import create_react_agent

        agent = create_react_agent(
            model=llm,
            tools=tools,
            state_modifier=system_prompt,
            checkpointer=checkpointer or MemorySaver(),
        )

    return agent


def get_thread_id(user_id: str, session_id: Optional[str] = None) -> str:
    """
    Generate thread_id for user session.

    Args:
        user_id: User identifier
        session_id: Optional session identifier

    Returns:
        Thread ID string
    """
    if session_id:
        return f"{user_id}-{session_id}"
    return user_id
