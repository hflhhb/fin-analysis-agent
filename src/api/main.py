"""FastAPI application main module with streaming support."""

import json
import logging
from contextlib import asynccontextmanager
from typing import Optional, List

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.store.memory import InMemoryStore

from src.config import get_settings
from src.agent import create_universal_agent, get_thread_id, stream_agent_response
from src.utils import setup_logging
from src.utils.constants import (
    get_last_message_content,
    build_analysis_request,
)

# Setup logging
setup_logging(level="INFO")
logger = logging.getLogger(__name__)

# Global instances for persistence
_checkpointer: Optional[InMemorySaver] = None
_store: Optional[InMemoryStore] = None


# Request/Response Models
class ChatRequest(BaseModel):
    user_id: str
    user_name: Optional[str] = None
    session_id: Optional[str] = None
    message: str


class ChatResponse(BaseModel):
    status: str
    thread_id: str
    response: str


class AnalyzeRequest(BaseModel):
    company_code: str
    user_id: str
    user_name: Optional[str] = None
    dimensions: Optional[str] = None


class AnalyzeResponse(BaseModel):
    status: str
    thread_id: str
    report: Optional[str] = None
    error: Optional[str] = None


class SkillListResponse(BaseModel):
    skills: list[dict]


class SubagentListResponse(BaseModel):
    subagents: list[dict]


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan events."""
    global _checkpointer, _store

    settings = get_settings()
    _checkpointer = InMemorySaver()
    _store = InMemoryStore()

    logger.info(f"Starting Universal Agent API...")
    logger.info(f"LLM Model: {settings.zhipu_model}")
    logger.info(f"API Base: {settings.zhipu_api_base}")

    yield

    logger.info("Shutting down Universal Agent API...")


app = FastAPI(
    title="Universal Agent API",
    description="""通用智能体 API，基于 Deep Agents 构建。

## 功能特性
- 多智能体协作：5个专业子智能体
- 动态技能加载
- 任务规划和跟踪
- 深度调研报告生成
- 流式输出支持

## 流式输出
使用 `/api/v1/chat/stream` 或 `/api/v1/analyze/stream` 获取实时流式响应。
返回 Server-Sent Events (SSE) 格式。
""",
    version="0.1.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
async def root():
    return {"name": "Universal Agent API", "version": "0.1.0", "status": "running"}


@app.get("/health")
async def health_check():
    return {"status": "healthy"}


@app.get("/api/v1/skills", response_model=SkillListResponse)
async def list_skills():
    """列出所有可用技能。"""
    from pathlib import Path

    skills_dir = Path("./skills")
    if not skills_dir.exists():
        logger.warning("Skills directory not found")
        return SkillListResponse(skills=[])

    skills_list = []
    for skill_path in skills_dir.iterdir():
        if skill_path.is_dir() and (skill_path / "SKILL.md").exists():
            try:
                content = (skill_path / "SKILL.md").read_text(encoding="utf-8")
                name = skill_path.name
                description = ""
                if content.startswith("---"):
                    parts = content.split("---", 2)
                    if len(parts) >= 3:
                        frontmatter = parts[1].strip()
                        for line in frontmatter.split("\n"):
                            if line.startswith("name:"):
                                name = line.split(":", 1)[1].strip()
                            elif line.startswith("description:"):
                                description = line.split(":", 1)[1].strip()
                skills_list.append({"id": skill_path.name, "name": name, "description": description})
            except Exception as e:
                logger.error(f"Error reading skill {skill_path}: {e}")

    logger.info(f"Found {len(skills_list)} skills")
    return SkillListResponse(skills=skills_list)


@app.get("/api/v1/subagents", response_model=SubagentListResponse)
async def list_subagents():
    """列出所有可用子智能体。"""
    from src.agent.subagents import get_all_subagents

    subagents_list = []
    for sub in get_all_subagents():
        subagents_list.append({
            "name": sub["name"],
            "tools_count": len(sub["tools"]),
            "description": sub["description"].split("。")[0][:100],
        })

    logger.info(f"Found {len(subagents_list)} subagents")
    return SubagentListResponse(subagents=subagents_list)


@app.post("/api/v1/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """与智能体对话（非流式）。"""
    logger.info(f"Chat request from user: {request.user_id}")

    try:
        thread_id = get_thread_id(request.user_id, request.session_id)
        agent = create_universal_agent(
            user_id=request.user_id,
            user_name=request.user_name,
            checkpointer=_checkpointer,
            store=_store,
        )

        config = {"configurable": {"thread_id": thread_id}}
        result = agent.invoke(
            {"messages": [{"role": "user", "content": request.message}]},
            config=config,
        )

        messages = result.get("messages", [])
        response_content = get_last_message_content(messages, "无法获取响应")

        logger.info(f"Chat completed for thread: {thread_id}")
        return ChatResponse(status="success", thread_id=thread_id, response=response_content)

    except Exception as e:
        logger.exception(f"Chat error: {e}")
        return ChatResponse(
            status="error",
            thread_id=get_thread_id(request.user_id, request.session_id),
            response=f"错误: {str(e)}",
        )


@app.post("/api/v1/chat/stream")
async def chat_stream(request: ChatRequest):
    """与智能体对话（流式输出）。"""
    logger.info(f"Stream chat request from user: {request.user_id}")

    async def generate():
        try:
            thread_id = get_thread_id(request.user_id, request.session_id)
            agent = create_universal_agent(
                user_id=request.user_id,
                user_name=request.user_name,
                checkpointer=_checkpointer,
                store=_store,
            )

            for event in stream_agent_response(agent, request.message, thread_id):
                yield f"data: {json.dumps(event, ensure_ascii=False)}\n\n"

            logger.info(f"Stream completed for thread: {thread_id}")

        except Exception as e:
            logger.exception(f"Stream error: {e}")
            data = {"type": "error", "message": str(e)}
            yield f"data: {json.dumps(data, ensure_ascii=False)}\n\n"

    return StreamingResponse(
        generate(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "Connection": "keep-alive", "X-Accel-Buffering": "no"},
    )


@app.post("/api/v1/analyze", response_model=AnalyzeResponse)
async def analyze_company(request: AnalyzeRequest):
    """分析指定上市公司（非流式）。"""
    logger.info(f"Analyze request: company={request.company_code}, user={request.user_id}")

    try:
        thread_id = get_thread_id(request.user_id)
        agent = create_universal_agent(
            user_id=request.user_id,
            user_name=request.user_name,
            checkpointer=_checkpointer,
            store=_store,
        )

        analysis_request = build_analysis_request(request.company_code, request.dimensions)

        config = {"configurable": {"thread_id": thread_id}}
        result = agent.invoke(
            {"messages": [{"role": "user", "content": analysis_request}]},
            config=config,
        )

        messages = result.get("messages", [])
        report_content = get_last_message_content(messages)

        logger.info(f"Analysis completed for {request.company_code}")
        return AnalyzeResponse(status="success", thread_id=thread_id, report=report_content)

    except Exception as e:
        logger.exception(f"Analysis error: {e}")
        return AnalyzeResponse(status="error", thread_id=get_thread_id(request.user_id), error=str(e))


@app.post("/api/v1/analyze/stream")
async def analyze_stream(request: AnalyzeRequest):
    """分析指定上市公司（流式输出）。"""
    logger.info(f"Stream analyze request: company={request.company_code}, user={request.user_id}")

    async def generate():
        try:
            thread_id = get_thread_id(request.user_id)
            agent = create_universal_agent(
                user_id=request.user_id,
                user_name=request.user_name,
                checkpointer=_checkpointer,
                store=_store,
            )

            # Send initial status
            data = {"type": "status", "message": f"开始分析 {request.company_code}..."}
            yield f"data: {json.dumps(data, ensure_ascii=False)}\n\n"

            analysis_request = build_analysis_request(request.company_code, request.dimensions)

            for event in stream_agent_response(agent, analysis_request, thread_id):
                yield f"data: {json.dumps(event, ensure_ascii=False)}\n\n"

            logger.info(f"Stream analysis completed for {request.company_code}")

        except Exception as e:
            logger.exception(f"Stream analysis error: {e}")
            data = {"type": "error", "message": str(e)}
            yield f"data: {json.dumps(data, ensure_ascii=False)}\n\n"

    return StreamingResponse(
        generate(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "Connection": "keep-alive", "X-Accel-Buffering": "no"},
    )


@app.get("/api/v1/sessions/{thread_id}/history")
async def get_session_history(thread_id: str):
    """获取会话历史。"""
    return {"thread_id": thread_id, "messages": []}
