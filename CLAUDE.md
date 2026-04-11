# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

`fin-analysis-agent` (Universal Agent) is a general-purpose agent framework built on Deep Agents SDK with dynamic skill loading capabilities.

## Technology Stack

- **Framework**: Deep Agents SDK (`deepagents` package)
- **LLM**: Zhipu GLM-5 (OpenAI-compatible API)
- **API Framework**: FastAPI
- **Package Manager**: uv

## Common Commands

```bash
# Install dependencies
uv sync

# Run development server
uv run universal-agent serve --reload

# Run interactive CLI
uv run universal-agent interactive

# List available skills
uv run universal-agent skills

# Run tests
uv run pytest

# Run linting
uv run ruff check .
uv run ruff format .
```

## Architecture

```
src/
├── agent/
│   └── main_agent.py   # create_universal_agent using Deep Agents SDK
├── tools/              # Custom tools (optional)
├── api/                # FastAPI routes
├── config/             # Configuration management
└── cli/                # Command-line interface
```

## Key Design Decisions

1. **Deep Agents SDK**: Uses `create_deep_agent` from `deepagents` package
2. **Model**: ChatOpenAI with Zhipu GLM-5 (OpenAI-compatible)
3. **Skills**: Loaded automatically from `./skills/` directory via SkillsMiddleware
4. **Persistence**: InMemorySaver checkpointer with thread_id for session management

## Deep Agents Built-in Tools

- `write_todos`: Task planning and tracking
- `ls`, `read_file`, `write_file`, `edit_file`, `glob`, `grep`: File operations
- `task`: Subagent delegation for context isolation

## Skill Format

```markdown
---
name: skill-name
description: Brief description for agent to decide when to use
---

# Skill Content
...
```

## Creating Custom Tools

```python
from langchain_core.tools import tool

@tool
def my_custom_tool(param: str) -> str:
    """Tool description."""
    return f"Result: {param}"
```

## Deep Agents Documentation

- Overview: https://docs.langchain.com/oss/python/deepagents/overview/
- Quickstart: https://docs.langchain.com/oss/python/deepagents/quickstart/
- Customization: https://docs.langchain.com/oss/python/deepagents/customization/
