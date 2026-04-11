"""Tests for the main agent."""

import pytest
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.store.memory import InMemoryStore

from src.agent import create_universal_agent, get_thread_id


def test_get_thread_id():
    """Test thread ID generation."""
    assert get_thread_id("user-001") == "user-001"
    assert get_thread_id("user-001", "session-001") == "user-001-session-001"


def test_create_agent():
    """Test agent creation."""
    checkpointer = InMemorySaver()
    store = InMemoryStore()

    agent = create_universal_agent(
        user_id="test-user",
        user_name="Test User",
        checkpointer=checkpointer,
        store=store,
    )

    assert agent is not None


@pytest.mark.asyncio
async def test_agent_invoke():
    """Test agent invocation (requires API key)."""
    checkpointer = InMemorySaver()
    store = InMemoryStore()

    agent = create_universal_agent(
        user_id="test-user",
        checkpointer=checkpointer,
        store=store,
    )

    result = agent.invoke(
        {"messages": [{"role": "user", "content": "你好"}]},
        config={"configurable": {"thread_id": "test-thread"}},
    )

    assert result is not None
    assert "messages" in result
