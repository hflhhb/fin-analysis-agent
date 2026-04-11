"""Main agent using Deep Agents SDK with multi-agent orchestration.

This module creates a universal agent that can:
1. Coordinate multiple specialized subagents
2. Load skills dynamically based on user questions
3. Plan and track multi-step tasks
4. Generate comprehensive analysis reports
"""

import logging
from typing import Optional, List, Generator, Any
from pathlib import Path

from langchain_openai import ChatOpenAI
from langgraph.checkpoint.memory import InMemorySaver
from pydantic import SecretStr

from src.config import get_settings
from src.utils.model import get_model

# Setup logger
logger = logging.getLogger(__name__)

# Cache for skills validation to avoid repeated file I/O
_skills_validation_cache: Optional[List[str]] = None


def _validate_skills_directory(skills_dirs: List[str]) -> List[str]:
    """Validate and filter skills directories (cached)."""
    global _skills_validation_cache
    if _skills_validation_cache is not None:
        return _skills_validation_cache

    valid_dirs = []
    for skills_dir in skills_dirs:
        path = Path(skills_dir)
        if path.exists() and path.is_dir():
            valid_skills = []
            for skill_path in path.iterdir():
                if skill_path.is_dir():
                    skill_file = skill_path / "SKILL.md"
                    if skill_file.exists():
                        try:
                            content = skill_file.read_text(encoding="utf-8")
                            if content.startswith("---"):
                                valid_skills.append(skill_path.name)
                            else:
                                logger.warning(f"Skill {skill_path.name} missing frontmatter")
                        except Exception as e:
                            logger.warning(f"Error reading skill {skill_path.name}: {e}")

            if valid_skills:
                valid_dirs.append(skills_dir)
                logger.debug(f"Valid skills in {skills_dir}: {valid_skills}")
            else:
                logger.warning(f"No valid skills found in {skills_dir}")
        else:
            logger.warning(f"Skills directory not found: {skills_dir}")

    _skills_validation_cache = valid_dirs if valid_dirs else []
    return _skills_validation_cache


def create_universal_agent(
    user_id: str,
    user_name: Optional[str] = None,
    tools: Optional[List] = None,
    skills_dirs: Optional[List[str]] = None,
    checkpointer: Optional[InMemorySaver] = None,
    store=None,
    subagents: Optional[List] = None,
    enable_skills: bool = False,  # Disabled by default due to SkillsMiddleware issue
):
    """
    Create a universal agent using Deep Agents SDK.

    Args:
        user_id: Unique identifier for the user
        user_name: Optional display name for the user
        tools: Optional list of additional tools
        skills_dirs: Optional list of skill directories
        checkpointer: Optional checkpointer for state persistence
        store: Optional store for long-term memory
        subagents: Optional list of subagent configurations
        enable_skills: Whether to enable skills loading (default False)

    Returns:
        Compiled Deep Agent
    """
    from deepagents import create_deep_agent
    from deepagents.backends import FilesystemBackend
    from src.tools.data_tools import get_company_tools
    from src.agent.subagents import get_all_subagents

    settings = get_settings()
    logger.info(f"Creating agent for user: {user_id}")
    logger.debug(f"Model: {settings.zhipu_model}, API Base: {settings.zhipu_api_base}")

    # Initialize LLM with Zhipu GLM-5 (OpenAI compatible)
    try:
        model = get_model()
        logger.info("LLM model initialized successfully")
    except Exception as e:
        logger.error(f"Failed to initialize LLM model: {e}")
        raise

    # Handle skills directory - DISABLED BY DEFAULT
    valid_skills_dirs = []
    if enable_skills and skills_dirs is None:
        skills_dirs = ["./skills/"]

    if enable_skills and skills_dirs:
        valid_skills_dirs = _validate_skills_directory(skills_dirs)
        if valid_skills_dirs:
            logger.info(f"Validated skills directories: {valid_skills_dirs}")
        else:
            logger.warning("No valid skills directories found, skills will be disabled")

    # Default subagents
    if subagents is None:
        subagents = get_all_subagents()
        logger.info(f"Loaded {len(subagents)} default subagents")
        for sub in subagents:
            logger.debug(f"  - {sub['name']}: {len(sub['tools'])} tools")

    # Default tools
    default_tools = get_company_tools()
    logger.debug(f"Loaded {len(default_tools)} default tools")

    # Build system prompt
    user_context = f"用户ID: {user_id}"
    if user_name:
        user_context += f", 用户名: {user_name}"

    system_prompt = f"""你是一个专业的智能助手，可以帮助用户完成各种任务，特别是上市公司深度调研分析。


## 用户信息
{user_context}

## 可用子智能体
你可以通过 task 工具委派任务给以下专业子智能体：

1. **financial-statement**: 财务报表分析专家
   - 分析资产负债表、利润表、现金流量表
   - 计算财务比率，识别财务风险

2. **notes-analysis**: 财务附注分析专家
   - 分析会计政策、关联交易、或有事项
   - 发现附注中的风险信号

3. **knowledge-graph**: 企业图谱分析专家
   - 分析股权结构、实际控制人
   - 构建公司关系图谱

4. **management-discussion**: 管理层讨论分析专家
   - 分析MD&A内容、战略方向
   - 评估风险因素和前瞻指引

5. **industry-chain**: 产业链分析专家
   - 分析产业链位置、上下游关系
   - 分析竞争格局和行业趋势

## 工作流程
当用户请求深度调研报告时，按以下步骤执行：

1. **规划任务**: 使用 write_todos 创建任务清单
2. **获取基本信息**: 使用 search_company 和 get_company_info
3. **委派分析任务**: 使用 task 工具并行委派给多个子智能体
4. **聚合分析结果**: 综合各子智能体的分析报告
5. **生成最终报告**: 输出结构化的深度调研报告

## 报告结构
生成的深度调研报告应包含以下章节：

1. 公司概况
2. 财务分析（来自 financial-statement 子智能体）
3. 附注分析（来自 notes-analysis 子智能体）
4. 公司治理分析（来自 knowledge-graph 子智能体）
5. 管理层讨论分析（来自 management-discussion 子智能体）
6. 产业链分析（来自 industry-chain 子智能体）
7. 风险提示
8. 投资建议

## 注意事项
- 始终使用中文回答问题
- 数据驱动，所有结论需有数据支撑
- 客观公正，充分披露风险因素
- 使用 write_todos 规划和跟踪任务进度
"""

    # Create deep agent
    try:
        logger.info("Creating deep agent...")

        # Prepare kwargs
        agent_kwargs = {
            "model": model,
            "tools": (tools or []) + default_tools,
            "system_prompt": system_prompt,
            "subagents": subagents,
            "backend": FilesystemBackend(root_dir="./"),
            "checkpointer": checkpointer,
            "store": store,
        }

        # Only add skills if we have valid directories AND enabled
        if enable_skills and valid_skills_dirs:
            agent_kwargs["skills"] = valid_skills_dirs
            logger.info(f"Skills enabled: {valid_skills_dirs}")

        agent = create_deep_agent(**agent_kwargs)
        logger.info("Agent created successfully")
        return agent


    except Exception as e:
        logger.error(f"Failed to create agent: {e}")
        raise


def create_financial_analysis_agent(
    user_id: str,
    user_name: Optional[str] = None,
    checkpointer: Optional[InMemorySaver] = None,
    store=None,
):
    """Create a financial analysis focused agent."""
    return create_universal_agent(
        user_id=user_id,
        user_name=user_name,
        checkpointer=checkpointer,
        store=store,
    )


# Alias for backward compatibility
create_agent = create_universal_agent


def get_thread_id(user_id: str, session_id: Optional[str] = None) -> str:
    """Generate thread ID for session management."""
    if session_id:
        return f"{user_id}-{session_id}"
    return user_id


# ============================================================
# Streaming Support
# ============================================================

def _sanitize_text(text: str) -> str:
    """Sanitize text to handle surrogate characters and other encoding issues."""
    if not text:
        return text
    if not isinstance(text, str):
        text = str(text)
    try:
        # Encode with surrogatepass to handle invalid surrogates, then decode
        return text.encode('utf-8', errors='surrogatepass').decode('utf-8', errors='replace')
    except Exception:
        # Fallback: replace problematic characters
        return text.encode('utf-8', errors='replace').decode('utf-8')


def stream_agent_response(
    agent,
    message: str,
    thread_id: str,
    stream_mode: List[str] = None,
) -> Generator[dict, None, None]:
    """
    Stream agent response with real-time updates.
    """
    if stream_mode is None:
        stream_mode = ["messages", "updates"]

    # Sanitize input message to prevent encoding issues
    message = _sanitize_text(message)

    logger.info(f"Starting stream for thread: {thread_id}")
    config = {"configurable": {"thread_id": thread_id}}

    try:
        for chunk in agent.stream(
            {"messages": [{"role": "user", "content": message}]},
            config=config,
            stream_mode=stream_mode,
            version="v2",
        ):
            chunk_type = chunk.get("type")
            logger.debug(f"Stream chunk: type={chunk_type}")

            if chunk_type == "messages":
                # Handle messages - data is a tuple (message_chunk, metadata)
                data = chunk.get("data")
                if isinstance(data, tuple) and len(data) >= 2:
                    message_chunk, metadata = data[0], data[1]
                    if hasattr(message_chunk, "content") and message_chunk.content:
                        yield {
                            "type": "token",
                            "content": _sanitize_text(message_chunk.content),
                            "node": metadata.get("langgraph_node", "unknown"),
                        }

            elif chunk_type == "updates":
                # Handle updates - data is a dict
                data = chunk.get("data")
                if isinstance(data, dict):
                    for node_name, state in data.items():
                        logger.debug(f"Node update: {node_name}")
                        yield {
                            "type": "update",
                            "node": node_name,
                            "data": _extract_update_summary(state),
                        }

        # Get final state
        final_state = agent.get_state(config)
        messages = final_state.values.get("messages", [])
        if messages:
            last_message = messages[-1]
            logger.info("Stream completed successfully")
            content = last_message.content if hasattr(last_message, "content") else str(last_message)
            yield {
                "type": "done",
                "message": _sanitize_text(content),
            }

    except Exception as e:
        logger.error(f"Stream error: {e}")
        yield {"type": "error", "message": str(e)}


def stream_agent_tokens(
    agent,
    message: str,
    thread_id: str,
) -> Generator[str, None, None]:
    """Stream only LLM tokens."""
    # Sanitize input message
    message = _sanitize_text(message)

    logger.info(f"Starting token stream for thread: {thread_id}")
    config = {"configurable": {"thread_id": thread_id}}

    try:
        for chunk in agent.stream(
            {"messages": [{"role": "user", "content": message}]},
            config=config,
            stream_mode="messages",
            version="v2",
        ):
            if chunk.get("type") == "messages":
                data = chunk.get("data")
                if isinstance(data, tuple) and len(data) >= 2:
                    message_chunk, metadata = data[0], data[1]
                    if hasattr(message_chunk, "content") and message_chunk.content:
                        yield _sanitize_text(message_chunk.content)

    except Exception as e:
        logger.error(f"Token stream error: {e}")
        yield f"\n[错误: {e}]"


def _extract_update_summary(state: dict) -> dict:
    """Extract summary from state update."""
    summary = {}

    if "todos" in state:
        todos = state["todos"]
        summary["todos"] = [
            {"content": t.get("content", ""), "status": t.get("status", "")}
            for t in todos
        ]

    messages = state.get("messages", [])
    if messages:
        last_msg = messages[-1] if messages else None
        if last_msg and hasattr(last_msg, "tool_calls") and last_msg.tool_calls:
            summary["tool_calls"] = [
                tc.get("name", "") for tc in last_msg.tool_calls
            ]

    return summary
