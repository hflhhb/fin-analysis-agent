# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

`fin-analysis-agent` is a Deep Agent system for deep research and analysis of listed company disclosure reports. It analyzes multiple dimensions: financial statements, notes, knowledge graphs, management discussions, and industry chain data.

## Technology Stack

- **Framework**: Deep Agents (built on LangChain/LangGraph)
- **LLM**: Zhipu GLM-5 (OpenAI-compatible API)
- **API Framework**: FastAPI
- **Package Manager**: uv

## Common Commands

```bash
# Install dependencies
uv sync

# Run development server
uv run uvicorn src.api.main:app --reload

# Run CLI
uv run python -m src.cli

# Run tests
uv run pytest

# Run linting
uv run ruff check .
uv run ruff format .
```

## Architecture

```
src/
├── agent/              # Deep Agent implementation
│   ├── main_agent.py   # Main orchestrator agent
│   └── subagents/      # Specialized subagents
├── tools/              # Custom tools for data fetching and analysis
├── api/                # FastAPI routes and schemas
├── config/             # Configuration management
└── cli/                # Command-line interface
```

## Key Design Decisions

1. **Deep Agents Framework**: Uses `create_deep_agent()` with middleware stack:
   - TodoListMiddleware: Task planning
   - SubAgentMiddleware: Delegation to specialized agents
   - MemoryMiddleware: Cross-session persistence

2. **Subagents**: Five specialized agents for different analysis dimensions:
   - `financial-statement`: Balance sheet, income statement, cash flow analysis
   - `notes-analysis`: Footnotes and detailed disclosures
   - `knowledge-graph`: Entity relationships and connections
   - `management-discussion`: MD&A section analysis
   - `industry-chain`: Supply chain and industry positioning

3. **Persistence Strategy**: Hybrid using CompositeBackend:
   - `/reports/`: Persistent storage (StoreBackend)
   - `/temp/`: Ephemeral workspace (StateBackend)

4. **User Context**: Thread-based isolation with `thread_id = f"{user_id}-{session_id}"`

## Configuration

Environment variables in `.env`:
```
ZHIPU_API_KEY=your_api_key
ZHIPU_API_BASE=https://open.bigmodel.cn/api/paas/v4/
DATABASE_URL=postgresql://...
```

## LangChain/LangGraph Notes

- This project uses Deep Agents which is built on LangGraph
- Always use `thread_id` in config for state persistence
- Subagents are stateless - provide complete instructions in single call
- Use LangChain tools with `@tool` decorator for custom functionality
