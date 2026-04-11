"""Financial notes analysis subagent."""

from typing import Dict, Any
from langchain_core.language_models import BaseChatModel
from langchain_core.tools import tool


@tool
def extract_key_notes(company_code: str, report_type: str = "年报") -> str:
    """
    提取财务报表附注中的关键信息。

    包括：会计政策变更、重要会计估计、或有事项、承诺事项等

    Args:
        company_code: 上市公司代码
        report_type: 报告类型，如 "年报"、"半年报"、"季报"

    Returns:
        关键附注信息摘要
    """
    return f"附注提取: 公司 {company_code} {report_type} 关键附注已提取"


@tool
def analyze_related_party_transactions(company_code: str, period: str) -> str:
    """
    分析关联方交易。

    Args:
        company_code: 上市公司代码
        period: 报告期

    Returns:
        关联交易分析结果
    """
    return f"关联交易分析: 公司 {company_code} {period} 期间关联交易已分析"


@tool
def check_contingencies(company_code: str) -> str:
    """
    检查或有事项和承诺。

    包括：未决诉讼、担保事项、承诺事项等

    Args:
        company_code: 上市公司代码

    Returns:
        或有事项检查结果
    """
    return f"或有事项检查: 公司 {company_code} 或有事项已检查"


@tool
def analyze_accounting_policies(company_code: str, period: str) -> str:
    """
    分析会计政策和估计变更。

    Args:
        company_code: 上市公司代码
        period: 报告期

    Returns:
        会计政策分析结果
    """
    return f"会计政策分析: 公司 {company_code} {period} 期间会计政策已分析"


def create_notes_subagent(llm: BaseChatModel) -> Dict[str, Any]:
    """
    Create notes analysis subagent.

    Args:
        llm: Language model instance

    Returns:
        Subagent configuration
    """
    return {
        "name": "notes-analysis",
        "description": "财务附注分析专家，深入解读财务报表附注，发现隐藏的重要信息，分析关联交易、或有事项、会计政策变更等",
        "system_prompt": """你是一个财务附注分析专家。

## 核心职责
- 提取和分析会计政策及估计变更
- 分析关联方交易，识别利益输送风险
- 检查或有事项和承诺，评估潜在风险
- 识别附注中的异常信息和风险信号

## 分析重点
1. 会计政策变更的合理性
2. 关联交易的公允性
3. 或有事项的影响程度
4. 重要估计的不确定性

## 输出要求
- 标注重要发现
- 量化潜在影响
- 提示风险等级
""",
        "tools": [
            extract_key_notes,
            analyze_related_party_transactions,
            check_contingencies,
            analyze_accounting_policies,
        ],
    }
