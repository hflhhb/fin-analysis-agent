"""Subagent configurations for financial analysis.

Each subagent is specialized for a specific analysis dimension:
- financial-statement: 财务报表分析
- notes-analysis: 附注分析
- knowledge-graph: 图谱分析
- management-discussion: 管理层讨论分析
- industry-chain: 产业链分析
"""

from typing import List, Dict, Any
from langchain_openai import ChatOpenAI
from pydantic import SecretStr

from src.config import get_settings
from src.tools.data_tools import (
    get_financial_statement_tools,
    get_notes_tools,
    get_graph_tools,
    get_management_tools,
    get_industry_tools,
)


def get_model():
    """Get the configured LLM model."""
    settings = get_settings()
    return ChatOpenAI(
        model=settings.zhipu_model,
        api_key=SecretStr(settings.zhipu_api_key),
        base_url=settings.zhipu_api_base,
    )


# ============================================================
# Subagent Definitions
# ============================================================

FINANCIAL_STATEMENT_SUBAGENT = {
    "name": "financial-statement",
    "description": """财务报表分析专家。负责分析资产负债表、利润表、现金流量表，计算财务比率，识别财务风险和机会。
适用于：分析公司财务状况、计算财务指标、识别财务风险。""",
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

## 工作流程
1. 使用 get_balance_sheet 获取资产负债表
2. 使用 get_income_statement 获取利润表
3. 使用 get_cash_flow_statement 获取现金流量表
4. 使用 get_financial_ratios 获取财务比率
5. 综合分析并输出结构化报告

## 输出要求
- 数据准确，计算无误
- 识别异常指标和趋势变化
- 提供风险预警和投资建议
- 使用中文输出
""",
    "tools": get_financial_statement_tools(),
}


NOTES_ANALYSIS_SUBAGENT = {
    "name": "notes-analysis",
    "description": """财务附注分析专家。深入解读财务报表附注，发现隐藏的重要信息，分析关联交易、或有事项、会计政策变更等。
适用于：分析财务附注、关联交易、或有事项。""",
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

## 工作流程
1. 使用 get_financial_notes 获取附注内容
2. 使用 get_related_party_transactions 获取关联交易明细
3. 分析识别风险点
4. 输出分析报告

## 输出要求
- 标注重要发现
- 量化潜在影响
- 提示风险等级
- 使用中文输出
""",
    "tools": get_notes_tools(),
}


KNOWLEDGE_GRAPH_SUBAGENT = {
    "name": "knowledge-graph",
    "description": """企业图谱分析专家。构建企业关系图谱，分析股权结构、关联关系、最终受益人等。
适用于：分析股权结构、公司关系、实际控制人。""",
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

## 工作流程
1. 使用 get_equity_structure 获取股权结构
2. 使用 get_company_relations 获取公司关系图谱
3. 构建关系网络图
4. 分析潜在风险

## 输出要求
- 图谱结构清晰
- 标注关键节点
- 识别潜在风险
- 使用中文输出
""",
    "tools": get_graph_tools(),
}


MANAGEMENT_DISCUSSION_SUBAGENT = {
    "name": "management-discussion",
    "description": """管理层讨论分析专家。分析MD&A章节，理解管理层观点、战略方向和风险判断。
适用于：分析管理层讨论、战略方向、风险因素。""",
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

## 工作流程
1. 使用 get_mda_content 获取MD&A内容
2. 使用 get_risk_factors 获取风险因素
3. 分析管理层观点和战略
4. 评估可信度

## 输出要求
- 提炼核心观点
- 评估可信度
- 对比历史表述一致性
- 使用中文输出
""",
    "tools": get_management_tools(),
}


INDUSTRY_CHAIN_SUBAGENT = {
    "name": "industry-chain",
    "description": """产业链分析专家。分析公司在产业链中的位置、上下游关系、竞争格局和行业趋势。
适用于：分析产业链位置、上下游关系、竞争对手。""",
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

## 工作流程
1. 使用 get_industry_position 获取产业链位置
2. 使用 get_upstream_downstream 获取上下游关系
3. 使用 get_competitors 获取竞争对手信息
4. 综合分析竞争态势

## 输出要求
- 明确产业链位置
- 量化议价能力
- 识别竞争优势
- 判断行业周期
- 使用中文输出
""",
    "tools": get_industry_tools(),
}


# ============================================================
# Subagent Collections
# ============================================================

def get_all_subagents() -> List[Dict[str, Any]]:
    """获取所有子智能体配置"""
    return [
        FINANCIAL_STATEMENT_SUBAGENT,
        NOTES_ANALYSIS_SUBAGENT,
        KNOWLEDGE_GRAPH_SUBAGENT,
        MANAGEMENT_DISCUSSION_SUBAGENT,
        INDUSTRY_CHAIN_SUBAGENT,
    ]


def get_financial_analysis_subagents() -> List[Dict[str, Any]]:
    """获取财务分析相关的子智能体（报表+附注）"""
    return [
        FINANCIAL_STATEMENT_SUBAGENT,
        NOTES_ANALYSIS_SUBAGENT,
    ]


def get_company_research_subagents() -> List[Dict[str, Any]]:
    """获取公司研究相关的子智能体（图谱+管理层）"""
    return [
        KNOWLEDGE_GRAPH_SUBAGENT,
        MANAGEMENT_DISCUSSION_SUBAGENT,
    ]


def get_subagent_by_name(name: str) -> Dict[str, Any]:
    """根据名称获取子智能体配置"""
    subagents = {
        "financial-statement": FINANCIAL_STATEMENT_SUBAGENT,
        "notes-analysis": NOTES_ANALYSIS_SUBAGENT,
        "knowledge-graph": KNOWLEDGE_GRAPH_SUBAGENT,
        "management-discussion": MANAGEMENT_DISCUSSION_SUBAGENT,
        "industry-chain": INDUSTRY_CHAIN_SUBAGENT,
    }
    return subagents.get(name)
