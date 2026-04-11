"""Subagents module."""

from typing import List, Dict, Any
from langchain_core.language_models import BaseChatModel

from .financial_statement import create_financial_statement_subagent
from .notes_analysis import create_notes_subagent
from .knowledge_graph import create_knowledge_graph_subagent
from .management_discussion import create_management_discussion_subagent
from .industry_chain import create_industry_chain_subagent


def get_all_subagents(llm: BaseChatModel) -> List[Dict[str, Any]]:
    """
    Get all configured subagents for the main agent.

    Args:
        llm: Language model instance

    Returns:
        List of subagent configurations
    """
    return [
        create_financial_statement_subagent(llm),
        create_notes_subagent(llm),
        create_knowledge_graph_subagent(llm),
        create_management_discussion_subagent(llm),
        create_industry_chain_subagent(llm),
    ]


__all__ = ["get_all_subagents"]
