"""Shared constants and utilities for the application."""

from typing import List, Optional

# Analysis dimension mapping
DIMENSION_MAP = {
    "financial": "财务报表",
    "notes": "附注",
    "graph": "企业图谱",
    "management": "管理层讨论",
    "industry": "产业链",
}

# Node display names for streaming output
NODE_DISPLAY_MAP = {
    "agent": "主智能体",
    "tools": "工具执行",
    "financial-statement": "财务报表分析",
    "notes-analysis": "附注分析",
    "knowledge-graph": "图谱分析",
    "management-discussion": "管理层讨论分析",
    "industry-chain": "产业链分析",
}


def parse_dimensions(dimensions: Optional[str]) -> List[str]:
    """Parse dimension string to Chinese names.

    Args:
        dimensions: Comma-separated dimension codes (e.g., "financial,notes,graph")

    Returns:
        List of Chinese dimension names
    """
    if not dimensions:
        return []
    return [DIMENSION_MAP.get(d, d) for d in dimensions.split(",")]


def build_analysis_request(company_code: str, dimensions: Optional[str] = None) -> str:
    """Build analysis request message.

    Args:
        company_code: Listed company code
        dimensions: Optional comma-separated dimension codes

    Returns:
        Analysis request message string
    """
    if dimensions:
        dim_names = parse_dimensions(dimensions)
        return f"请对上市公司 {company_code} 进行以下维度的分析：{', '.join(dim_names)}"
    return f"请对上市公司 {company_code} 进行深度调研分析。请调用所有相关子智能体进行分析。"


def get_last_message_content(messages: List, default: str = "") -> str:
    """Extract content from the last message safely.

    Args:
        messages: List of message objects
        default: Default value if no content found

    Returns:
        Message content string or default
    """
    if not messages:
        return default
    last_message = messages[-1]
    if hasattr(last_message, "content"):
        return last_message.content
    return str(last_message) if last_message else default
