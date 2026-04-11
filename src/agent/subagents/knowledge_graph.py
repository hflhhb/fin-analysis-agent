"""Knowledge graph analysis subagent."""

from typing import Dict, Any
from langchain_core.language_models import BaseChatModel
from langchain_core.tools import tool


@tool
def build_company_graph(company_code: str) -> str:
    """
    构建公司关系图谱。

    包括：股权结构、对外投资、关联公司等

    Args:
        company_code: 上市公司代码

    Returns:
        关系图谱构建结果
    """
    return f"关系图谱: 公司 {company_code} 关系图谱已构建"


@tool
def analyze_equity_structure(company_code: str) -> str:
    """
    分析股权结构。

    包括：实际控制人、一致行动人、股权质押情况等

    Args:
        company_code: 上市公司代码

    Returns:
        股权结构分析结果
    """
    return f"股权结构分析: 公司 {company_code} 股权结构已分析"


@tool
def trace_beneficial_owners(company_code: str) -> str:
    """
    追溯最终受益人。

    Args:
        company_code: 上市公司代码

    Returns:
        最终受益人追溯结果
    """
    return f"受益人追溯: 公司 {company_code} 最终受益人已追溯"


@tool
def identify_key_persons(company_code: str) -> str:
    """
    识别关键人员及其关联网络。

    包括：董事、监事、高管及其在其他公司的任职情况

    Args:
        company_code: 上市公司代码

    Returns:
        关键人员识别结果
    """
    return f"关键人员识别: 公司 {company_code} 关键人员已识别"


def create_knowledge_graph_subagent(llm: BaseChatModel) -> Dict[str, Any]:
    """
    Create knowledge graph analysis subagent.

    Args:
        llm: Language model instance

    Returns:
        Subagent configuration
    """
    return {
        "name": "knowledge-graph",
        "description": "企业图谱分析专家，构建企业关系图谱，分析股权结构、关联关系、最终受益人等",
        "system_prompt": """你是一个企业图谱分析专家。

## 核心职责
- 构建企业关系图谱
- 分析股权结构和控制权
- 追溯最终受益人
- 识别关键人员及其关联网络

## 分析重点
1. 实际控制人认定
2. 股权质押风险
3. 关联公司网络
4. 人员交叉任职

## 输出要求
- 图谱结构清晰
- 标注关键节点
- 识别潜在风险
""",
        "tools": [
            build_company_graph,
            analyze_equity_structure,
            trace_beneficial_owners,
            identify_key_persons,
        ],
    }
