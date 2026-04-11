"""Tools module."""

from typing import List
from langchain_core.tools import BaseTool

from .data_fetchers import (
    get_company_info,
    get_financial_data,
    get_report_list,
    search_company,
)
from .report_generators import (
    generate_report,
    save_report_to_file,
    export_to_pdf,
)


def get_all_tools() -> List[BaseTool]:
    """
    Get all available tools for the agent.

    Returns:
        List of tool instances
    """
    return [
        # Data fetchers
        get_company_info,
        get_financial_data,
        get_report_list,
        search_company,
        # Report generators
        generate_report,
        save_report_to_file,
        export_to_pdf,
    ]


__all__ = ["get_all_tools"]
