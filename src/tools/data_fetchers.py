"""Data fetching tools for financial analysis."""

from langchain_core.tools import tool


@tool
def search_company(query: str) -> str:
    """
    搜索上市公司。

    Args:
        query: 搜索关键词，可以是公司名称、股票代码等

    Returns:
        匹配的公司列表
    """
    # TODO: 对接实际数据源
    return f"搜索结果: 找到与 '{query}' 相关的公司"


@tool
def get_company_info(company_code: str) -> str:
    """
    获取公司基本信息。

    包括：公司名称、行业、上市时间、注册资本等

    Args:
        company_code: 上市公司代码，如 "000001"

    Returns:
        公司基本信息
    """
    # TODO: 对接实际数据源
    return f"公司信息: {company_code} - 基本信息已获取"


@tool
def get_financial_data(company_code: str, data_type: str, period: str) -> str:
    """
    获取财务数据。

    Args:
        company_code: 上市公司代码
        data_type: 数据类型，如 "balance_sheet", "income_statement", "cash_flow"
        period: 报告期，如 "2024Q3", "2024年报"

    Returns:
        财务数据
    """
    # TODO: 对接实际数据源
    return f"财务数据: 公司 {company_code} {period} {data_type} 数据已获取"


@tool
def get_report_list(company_code: str, report_type: str = "全部") -> str:
    """
    获取公司公告报告列表。

    Args:
        company_code: 上市公司代码
        report_type: 报告类型，如 "年报", "半年报", "季报", "全部"

    Returns:
        报告列表
    """
    # TODO: 对接实际数据源
    return f"报告列表: 公司 {company_code} {report_type} 类型报告列表已获取"
