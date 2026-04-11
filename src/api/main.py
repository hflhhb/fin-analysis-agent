"""FastAPI application main module."""

from contextlib import asynccontextmanager
from typing import Optional

from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from src.config import get_settings
from src.agent import create_fin_analysis_agent, get_thread_id


# Request/Response Models
class AnalysisRequest(BaseModel):
    """Analysis request model."""

    company_code: str
    user_id: str
    user_name: Optional[str] = None
    session_id: Optional[str] = None
    analysis_type: str = "深度调研报告"
    message: str = "请对该公司进行深度调研分析"


class AnalysisResponse(BaseModel):
    """Analysis response model."""

    status: str
    thread_id: str
    result: Optional[str] = None
    error: Optional[str] = None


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


# Lifespan context manager
@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan events."""
    # Startup
    settings = get_settings()
    print(f"Starting Fin Analysis Agent API...")
    print(f"LLM Model: {settings.zhipu_model}")
    print(f"API Base: {settings.zhipu_api_base}")

    yield

    # Shutdown
    print("Shutting down Fin Analysis Agent API...")


# Create FastAPI app
app = FastAPI(
    title="Fin Analysis Agent API",
    description="上市公司深度调研分析智能体 API",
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
        "name": "Fin Analysis Agent API",
        "version": "0.1.0",
        "status": "running",
    }


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy"}


@app.post("/api/v1/analyze", response_model=AnalysisResponse)
async def analyze_company(request: AnalysisRequest):
    """
    Analyze a listed company.

    This endpoint triggers a comprehensive analysis of the specified company.
    """
    try:
        # Create thread ID for user session
        thread_id = get_thread_id(request.user_id, request.session_id)

        # Create agent instance
        agent = create_fin_analysis_agent(
            user_id=request.user_id,
            user_name=request.user_name,
        )

        # Prepare input message
        input_message = f"请对上市公司 {request.company_code} 进行{request.analysis_type}。{request.message}"

        # Run agent
        config = {"configurable": {"thread_id": thread_id}}
        result = agent.invoke(
            {"messages": [{"role": "user", "content": input_message}]},
            config=config,
        )

        # Extract response
        last_message = result.get("messages", [])[-1] if result.get("messages") else None
        response_content = last_message.content if last_message else None

        return AnalysisResponse(
            status="success",
            thread_id=thread_id,
            result=response_content,
        )

    except Exception as e:
        return AnalysisResponse(
            status="error",
            thread_id=get_thread_id(request.user_id, request.session_id),
            error=str(e),
        )


@app.post("/api/v1/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """
    Interactive chat with the analysis agent.

    Use this endpoint for multi-turn conversations about company analysis.
    """
    try:
        # Create/get thread ID
        thread_id = get_thread_id(request.user_id, request.session_id)

        # Create agent instance
        agent = create_fin_analysis_agent(
            user_id=request.user_id,
            user_name=request.user_name,
        )

        # Run agent with the message
        config = {"configurable": {"thread_id": thread_id}}
        result = agent.invoke(
            {"messages": [{"role": "user", "content": request.message}]},
            config=config,
        )

        # Extract response
        last_message = result.get("messages", [])[-1] if result.get("messages") else None
        response_content = last_message.content if last_message else "无法获取响应"

        return ChatResponse(
            status="success",
            thread_id=thread_id,
            response=response_content,
        )

    except Exception as e:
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
