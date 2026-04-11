"""FastAPI application main module."""

from contextlib import asynccontextmanager
from typing import Optional

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.store.memory import InMemoryStore

from src.config import get_settings
from src.agent import create_universal_agent, get_thread_id


# Global instances for persistence
_checkpointer: Optional[InMemorySaver] = None
_store: Optional[InMemoryStore] = None


# Request/Response Models
class ChatRequest(BaseModel):
    """Chat request model for interactive conversation."""

    user_id: str
    user_name: Optional[str] = None
    session_id: Optional[str] = None
    message: str


class ChatResponse(BaseModel):
    """Chat response model."""

    status: str
    thread_id: str
    response: str


class SkillListResponse(BaseModel):
    """Skill list response model."""

    skills: list[str]


# Lifespan context manager
@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan events."""
    global _checkpointer, _store

    # Startup
    settings = get_settings()
    _checkpointer = InMemorySaver()
    _store = InMemoryStore()

    print(f"Starting Universal Agent API...")
    print(f"LLM Model: {settings.zhipu_model}")
    print(f"API Base: {settings.zhipu_api_base}")

    yield

    # Shutdown
    print("Shutting down Universal Agent API...")


# Create FastAPI app
app = FastAPI(
    title="Universal Agent API",
    description="通用智能体 API，基于 Deep Agents 构建，支持动态技能加载",
    version="0.1.0",
    lifespan=lifespan,
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "name": "Universal Agent API",
        "version": "0.1.0",
        "status": "running",
    }


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy"}


@app.get("/api/v1/skills", response_model=SkillListResponse)
async def list_skills():
    """
    List all available skills from the skills directory.
    """
    from pathlib import Path

    skills_dir = Path("./skills")
    if not skills_dir.exists():
        return SkillListResponse(skills=[])

    skills = []
    for skill_path in skills_dir.iterdir():
        if skill_path.is_dir() and (skill_path / "SKILL.md").exists():
            skills.append(skill_path.name)

    return SkillListResponse(skills=skills)


@app.post("/api/v1/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """
    Interactive chat with the agent.

    The agent can:
    - Answer general questions
    - Load skills dynamically based on your needs
    - Perform various tasks based on loaded skills
    - Plan and track multi-step tasks
    """
    try:
        # Create/get thread ID
        thread_id = get_thread_id(request.user_id, request.session_id)

        # Create agent instance
        agent = create_universal_agent(
            user_id=request.user_id,
            user_name=request.user_name,
            checkpointer=_checkpointer,
            store=_store,
        )

        # Run agent with the message
        config = {"configurable": {"thread_id": thread_id}}
        result = agent.invoke(
            {"messages": [{"role": "user", "content": request.message}]},
            config=config,
        )

        # Extract response
        messages = result.get("messages", [])
        last_message = messages[-1] if messages else None

        if last_message:
            if hasattr(last_message, "content"):
                response_content = last_message.content
            else:
                response_content = str(last_message)
        else:
            response_content = "无法获取响应"

        return ChatResponse(
            status="success",
            thread_id=thread_id,
            response=response_content,
        )

    except Exception as e:
        import traceback
        traceback.print_exc()
        return ChatResponse(
            status="error",
            thread_id=get_thread_id(request.user_id, request.session_id),
            response=f"错误: {str(e)}",
        )


@app.get("/api/v1/sessions/{thread_id}/history")
async def get_session_history(thread_id: str):
    """
    Get the conversation history for a session.
    """
    # TODO: Implement session history retrieval
    return {
        "thread_id": thread_id,
        "messages": [],
    }
