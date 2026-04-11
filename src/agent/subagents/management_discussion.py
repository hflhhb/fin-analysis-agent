"""Management discussion and analysis subagent."""

from typing import Dict, Any
from langchain_core.language_models import BaseChatModel
from langchain_core.tools import tool


@tool
def extract_mda_content(company_code: str, period: str) -> str:
    """
    提取管理层讨论与分析(MD&A)内容。

    Args:
        company_code: 上市公司代码
        period: 报告期

    Returns:
        MD&A内容摘要
    """
    return f"MD&A提取: 公司 {company_code} {period} 期间MD&A内容已提取"


@tool
def analyze_business_strategy(company_code: str) -> str:
    """
    分析公司业务战略。

    Args:
        company_code: 上市公司代码

    Returns:
        业务战略分析结果
    """
    return f"战略分析: 公司 {company_code} 业务战略已分析"


@tool
def analyze_risk_factors(company_code: str) -> str:
    """
    分析风险因素。

    包括：市场风险、经营风险、财务风险等

    Args:
        company_code: 上市公司代码

    Returns:
        风险因素分析结果
    """
    return f"风险因素分析: 公司 {company_code} 风险因素已分析"


@tool
def extract_forward_statements(company_code: str, period: str) -> str:
    """
    提取前瞻性陈述。

    包括：业绩预测、发展规划、投资计划等

    Args:
        company_code: 上市公司代码
        period: 报告期

    Returns:
        前瞻性陈述摘要
    """
    return f"前瞻性陈述: 公司 {company_code} {period} 期间前瞻性陈述已提取"


@tool
def analyze_tone_sentiment(company_code: str, period: str) -> str:
    """
    分析管理层语调和情绪。

    识别管理层的乐观/悲观倾向、诚信度信号

    Args:
        company_code: 上市公司代码
        period: 报告期

    Returns:
        语调分析结果
    """
    return f"语调分析: 公司 {company_code} {period} 期间管理层语调已分析"


def create_management_discussion_subagent(llm: BaseChatModel) -> Dict[str, Any]:
    """
    Create management discussion analysis subagent.

    Args:
        llm: Language model instance

    Returns:
        Subagent configuration
    """
    return {
        "name": "management-discussion",
        "description": "管理层讨论分析专家，分析MD&A章节，理解管理层观点、战略方向和风险判断",
        "system_prompt": """你是一个管理层讨论分析专家。

## 核心职责
- 提取和分析MD&A关键内容
- 解读管理层战略意图
- 评估风险因素披露
- 分析管理层语调和情绪

## 分析重点
1. 业务回顾与展望的一致性
2. 风险披露的充分性
3. 前瞻性陈述的可信度
4. 管理层语调的信号

## 输出要求
- 提炼核心观点
- 评估可信度
- 对比历史表述一致性
""",
        "tools": [
            extract_mda_content,
            analyze_business_strategy,
            analyze_risk_factors,
            extract_forward_statements,
            analyze_tone_sentiment,
        ],
    }
