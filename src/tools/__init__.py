"""Tools module.

This module provides:
1. Data fetching tools for financial analysis
2. Tool collections for different subagents
"""

from typing import List

from .data_tools import (
    # Company tools
    search_company,
    get_company_info,
    get_report_list,
    # Financial statement tools
    get_balance_sheet,
    get_income_statement,
    get_cash_flow_statement,
    get_financial_ratios,
    # Notes tools
    get_financial_notes,
    get_related_party_transactions,
    # Graph tools
    get_equity_structure,
    get_company_relations,
    # Management tools
    get_mda_content,
    get_risk_factors,
    # Industry tools
    get_industry_position,
    get_upstream_downstream,
    get_competitors,
    # Tool collections
    get_company_tools,
    get_financial_statement_tools,
    get_notes_tools,
    get_graph_tools,
    get_management_tools,
    get_industry_tools,
    get_all_data_tools,
)


def get_all_tools() -> List:
    """
    Get all available tools.

    Deep Agents provides built-in tools:
    - write_todos: Task planning
    - ls, read_file, write_file, edit_file, glob, grep: File operations
    - task: Subagent delegation

    This function returns our custom data fetching tools.

    Returns:
        List of custom tool instances
    """
    return get_all_data_tools()


__all__ = [
    # Company tools
    "search_company",
    "get_company_info",
    "get_report_list",
    # Financial statement tools
    "get_balance_sheet",
    "get_income_statement",
    "get_cash_flow_statement",
    "get_financial_ratios",
    # Notes tools
    "get_financial_notes",
    "get_related_party_transactions",
    # Graph tools
    "get_equity_structure",
    "get_company_relations",
    # Management tools
    "get_mda_content",
    "get_risk_factors",
    # Industry tools
    "get_industry_position",
    "get_upstream_downstream",
    "get_competitors",
    # Tool collections
    "get_company_tools",
    "get_financial_statement_tools",
    "get_notes_tools",
    "get_graph_tools",
    "get_management_tools",
    "get_industry_tools",
    "get_all_data_tools",
    "get_all_tools",
]
