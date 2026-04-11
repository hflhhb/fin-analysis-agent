"""Financial statement analysis subagent."""

from typing import Dict, Any
from langchain_core.language_models import BaseChatModel
from langchain_core.tools import tool


@tool
def analyze_balance_sheet(company_code: str, period: str) -> str:
    """
    分析资产负债表。

    Args:
        company_code: 上市公司代码
        period: 报告期，如 "2024Q3", "2024年报"

    Returns:
        分析结果摘要
    """
    # TODO: 实现实际的数据获取和分析逻辑
    return f"资产负债表分析: 公司 {company_code} {period} 期间数据已分析"


@tool
def analyze_income_statement(company_code: str, period: str) -> str:
    """
    分析利润表。

    Args:
        company_code: 上市公司代码
        period: 报告期

    Returns:
        分析结果摘要
    """
    return f"利润表分析: 公司 {company_code} {period} 期间数据已分析"


@tool
def analyze_cash_flow(company_code: str, period: str) -> str:
    """
    分析现金流量表。

    Args:
        company_code: 上市公司代码
        period: 报告期

    Returns:
        分析结果摘要
    """
    return f"现金流量表分析: 公司 {company_code} {period} 期间数据已分析"


@tool
def calculate_financial_ratios(company_code: str, period: str) -> str:
    """
    计算财务比率指标。

    包括：ROE、ROA、毛利率、净利率、资产负债率、流动比率等

    Args:
        company_code: 上市公司代码
        period: 报告期

    Returns:
        财务比率计算结果
    """
    return f"财务比率计算: 公司 {company_code} {period} 期间各项指标已计算"


def create_financial_statement_subagent(llm: BaseChatModel) -> Dict[str, Any]:
    """
    Create financial statement analysis subagent.

    Args:
        llm: Language model instance

    Returns:
        Subagent configuration
    """
    return {
        "name": "financial-statement",
        "description": "财务报表分析专家，负责分析资产负债表、利润表、现金流量表，计算财务比率，识别财务风险和机会",
        "system_prompt": """你是一个财务报表分析专家。

## 核心职责
- 分析资产负债表，评估资产结构和偿债能力
- 分析利润表，评估盈利能力和成本结构
- 分析现金流量表，评估现金流健康度
- 计算和解读关键财务比率

## 分析框架
1. 水平分析（同比、环比变化）
2. 垂直分析（结构占比）
3. 比率分析（流动性、盈利性、偿债能力）
4. 杜邦分析

## 输出要求
- 数据准确，计算无误
- 识别异常指标和趋势变化
- 提供风险预警和投资建议
""",
        "tools": [
            analyze_balance_sheet,
            analyze_income_statement,
            analyze_cash_flow,
            calculate_financial_ratios,
        ],
    }
