"""Main agent using Deep Agents SDK with dynamic skill loading."""

from typing import Optional, List

from langchain_openai import ChatOpenAI
from langgraph.checkpoint.memory import InMemorySaver
from pydantic import SecretStr

from src.config import get_settings


def create_universal_agent(
    user_id: str,
    user_name: Optional[str] = None,
    tools: Optional[List] = None,
    skills_dirs: Optional[List[str]] = None,
    checkpointer: Optional[InMemorySaver] = None,
    store=None,
):
    """
    Create a universal agent using Deep Agents SDK.

    This agent can handle various tasks by loading appropriate skills
    based on user questions.

    Args:
        user_id: Unique identifier for the user
        user_name: Optional display name for the user
        tools: Optional list of additional tools
        skills_dirs: Optional list of skill directories
        checkpointer: Optional checkpointer for state persistence
        store: Optional store for long-term memory

    Returns:
        Compiled Deep Agent
    """
    from deepagents import create_deep_agent
    from deepagents.backends import FilesystemBackend

    settings = get_settings()

    # Initialize LLM with Zhipu GLM-5 (OpenAI compatible)
    model = ChatOpenAI(
        model=settings.zhipu_model,
        api_key=SecretStr(settings.zhipu_api_key),
        base_url=settings.zhipu_api_base,
    )

    # Default skills directory
    if skills_dirs is None:
        skills_dirs = ["./skills/"]

    # Build system prompt with user context
    user_context = f"用户ID: {user_id}"
    if user_name:
        user_context += f", 用户名: {user_name}"

    system_prompt = f"""你是一个智能助手，可以帮助用户完成各种任务。

## 用户信息
{user_context}

## 工作方式
1. 根据用户的问题，判断是否需要加载特定技能
2. 使用 load_skill 工具加载相关技能（如果可用）
3. 根据技能指导完成任务
4. 如果没有合适的技能，使用通用知识回答

## 核心能力
- 回答问题和提供建议
- 信息分析和整理
- 文档编写和总结
- 数据处理和计算
- 代码辅助

请根据用户的具体需求，灵活运用你的能力来帮助用户。
始终使用中文回答问题，除非用户明确要求使用其他语言。
"""

    # Create deep agent with skills and backend
    agent = create_deep_agent(
        model=model,
        tools=tools or [],
        system_prompt=system_prompt,
        skills=skills_dirs,
        backend=FilesystemBackend(root_dir="./"),
        checkpointer=checkpointer,
        store=store,
    )

    return agent


# Alias for backward compatibility
create_agent = create_universal_agent
create_fin_analysis_agent = create_universal_agent


def get_thread_id(user_id: str, session_id: Optional[str] = None) -> str:
    """
    Generate thread ID for session management.

    Args:
        user_id: User identifier
        session_id: Optional session identifier

    Returns:
        Thread ID string
    """
    if session_id:
        return f"{user_id}-{session_id}"
    return user_id
