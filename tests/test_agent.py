"""Tests for the main agent."""

import pytest
from src.agent import create_fin_analysis_agent, get_thread_id


def test_get_thread_id():
    """Test thread ID generation."""
    # Without session_id
    assert get_thread_id("user-001") == "user-001"

    # With session_id
    assert get_thread_id("user-001", "session-001") == "user-001-session-001"


def test_create_agent():
    """Test agent creation."""
    agent = create_fin_analysis_agent(
        user_id="test-user",
        user_name="Test User",
    )

    assert agent is not None


@pytest.mark.asyncio
async def test_agent_invoke():
    """Test agent invocation."""
    agent = create_fin_analysis_agent(user_id="test-user")

    result = agent.invoke(
        {"messages": [{"role": "user", "content": "你好"}]},
        config={"configurable": {"thread_id": "test-thread"}},
    )

    assert result is not None
    assert "messages" in result
