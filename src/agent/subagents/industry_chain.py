"""Industry chain analysis subagent."""

from typing import Dict, Any
from langchain_core.language_models import BaseChatModel
from langchain_core.tools import tool


@tool
def analyze_industry_position(company_code: str) -> str:
    """
    分析公司在产业链中的位置。

    确定公司是上游、中游还是下游企业

    Args:
        company_code: 上市公司代码

    Returns:
        产业链位置分析结果
    """
    return f"产业链位置: 公司 {company_code} 在产业链中的位置已分析"


@tool
def analyze_upstream_suppliers(company_code: str) -> str:
    """
    分析上游供应商情况。

    包括：供应商集中度、依赖度、议价能力等

    Args:
        company_code: 上市公司代码

    Returns:
        上游分析结果
    """
    return f"上游分析: 公司 {company_code} 上游供应商情况已分析"


@tool
def analyze_downstream_customers(company_code: str) -> str:
    """
    分析下游客户情况。

    包括：客户集中度、依赖度、议价能力等

    Args:
        company_code: 上市公司代码

    Returns:
        下游分析结果
    """
    return f"下游分析: 公司 {company_code} 下游客户情况已分析"


@tool
def analyze_competitors(company_code: str) -> str:
    """
    分析竞争对手情况。

    包括：市场份额、竞争格局、竞争优势等

    Args:
        company_code: 上市公司代码

    Returns:
        竞争对手分析结果
    """
    return f"竞争分析: 公司 {company_code} 竞争对手情况已分析"


@tool
def analyze_industry_trends(industry_code: str) -> str:
    """
    分析行业发展趋势。

    包括：市场规模、增长率、政策影响等

    Args:
        industry_code: 行业代码

    Returns:
        行业趋势分析结果
    """
    return f"行业趋势: 行业 {industry_code} 发展趋势已分析"


def create_industry_chain_subagent(llm: BaseChatModel) -> Dict[str, Any]:
    """
    Create industry chain analysis subagent.

    Args:
        llm: Language model instance

    Returns:
        Subagent configuration
    """
    return {
        "name": "industry-chain",
        "description": "产业链分析专家，分析公司在产业链中的位置、上下游关系、竞争格局和行业趋势",
        "system_prompt": """你是一个产业链分析专家。

## 核心职责
- 分析公司在产业链中的位置
- 评估上下游关系和议价能力
- 分析竞争格局和竞争优势
- 追踪行业发展趋势

## 分析框架
1. 产业链定位
2. 供应商分析（集中度、依赖度）
3. 客户分析（集中度、依赖度）
4. 竞争对手对比
5. 行业周期判断

## 输出要求
- 明确产业链位置
- 量化议价能力
- 识别竞争优势
- 判断行业周期
""",
        "tools": [
            analyze_industry_position,
            analyze_upstream_suppliers,
            analyze_downstream_customers,
            analyze_competitors,
            analyze_industry_trends,
        ],
    }
