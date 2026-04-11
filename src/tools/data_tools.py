"""Data fetching tools for financial analysis.

These tools interface with your existing data sources to fetch
company information, financial data, and reports.
"""

from typing import Optional
from langchain_core.tools import tool


# ============================================================
# Company Information Tools
# ============================================================

@tool
def search_company(query: str) -> str:
    """
    搜索上市公司。

    Args:
        query: 搜索关键词，可以是公司名称、股票代码等

    Returns:
        匹配的公司列表，包含公司代码、名称、行业等信息
    """
    # TODO: 对接实际数据源 API
    # 示例返回格式
    return f"""搜索结果:
1. 000001.SZ - 平安银行 - 金融业
2. 000002.SZ - 万科A - 房地产
3. 600000.SH - 浦发银行 - 金融业

找到与 '{query}' 相关的公司"""


@tool
def get_company_info(company_code: str) -> str:
    """
    获取公司基本信息。

    包括：公司名称、行业、上市时间、注册资本、主营业务等

    Args:
        company_code: 上市公司代码，如 "000001"

    Returns:
        公司基本信息
    """
    # TODO: 对接实际数据源
    return f"""公司信息 [{company_code}]:
- 公司名称: 平安银行股份有限公司
- 行业: 金融业-货币金融服务
- 上市时间: 1991-04-03
- 注册资本: 194.06亿元
- 主营业务: 吸收公众存款；发放短期、中期和长期贷款；办理国内外结算等"""


@tool
def get_report_list(company_code: str, report_type: str = "年报") -> str:
    """
    获取公司公告报告列表。

    Args:
        company_code: 上市公司代码
        report_type: 报告类型，如 "年报", "半年报", "季报"

    Returns:
        报告列表
    """
    # TODO: 对接实际数据源
    return f"""报告列表 [{company_code}] - {report_type}:
1. 2024年年度报告 - 2025-03-15
2. 2023年年度报告 - 2024-03-20
3. 2022年年度报告 - 2023-03-18"""


# ============================================================
# Financial Statement Tools
# ============================================================

@tool
def get_balance_sheet(company_code: str, period: str) -> str:
    """
    获取资产负债表数据。

    Args:
        company_code: 上市公司代码
        period: 报告期，如 "2024Q3", "2024年报"

    Returns:
        资产负债表数据（JSON格式）
    """
    # TODO: 对接实际数据源
    return f"""资产负债表 [{company_code}] {period}:
{{
  "流动资产": 1500000000000,
  "非流动资产": 800000000000,
  "资产总计": 2300000000000,
  "流动负债": 1200000000000,
  "非流动负债": 300000000000,
  "负债合计": 1500000000000,
  "股东权益": 800000000000
}}"""


@tool
def get_income_statement(company_code: str, period: str) -> str:
    """
    获取利润表数据。

    Args:
        company_code: 上市公司代码
        period: 报告期

    Returns:
        利润表数据（JSON格式）
    """
    # TODO: 对接实际数据源
    return f"""利润表 [{company_code}] {period}:
{{
  "营业收入": 150000000000,
  "营业成本": 80000000000,
  "营业利润": 45000000000,
  "利润总额": 48000000000,
  "净利润": 38000000000,
  "归母净利润": 37000000000
}}"""


@tool
def get_cash_flow_statement(company_code: str, period: str) -> str:
    """
    获取现金流量表数据。

    Args:
        company_code: 上市公司代码
        period: 报告期

    Returns:
        现金流量表数据（JSON格式）
    """
    # TODO: 对接实际数据源
    return f"""现金流量表 [{company_code}] {period}:
{{
  "经营活动现金流": 50000000000,
  "投资活动现金流": -20000000000,
  "筹资活动现金流": -15000000000,
  "现金净增加额": 15000000000
}}"""


@tool
def get_financial_ratios(company_code: str, period: str) -> str:
    """
    获取财务比率指标。

    包括：ROE、ROA、毛利率、净利率、资产负债率、流动比率等

    Args:
        company_code: 上市公司代码
        period: 报告期

    Returns:
        财务比率数据
    """
    # TODO: 对接实际数据源或计算
    return f"""财务比率 [{company_code}] {period}:
- ROE: 12.5%
- ROA: 1.65%
- 毛利率: 46.7%
- 净利率: 25.3%
- 资产负债率: 65.2%
- 流动比率: 1.25
- 速动比率: 1.15"""


# ============================================================
# Financial Notes Tools
# ============================================================

@tool
def get_financial_notes(company_code: str, period: str) -> str:
    """
    获取财务报表附注。

    包括：会计政策、重要会计估计、关联交易、或有事项等

    Args:
        company_code: 上市公司代码
        period: 报告期

    Returns:
        附注内容摘要
    """
    # TODO: 对接实际数据源
    return f"""财务附注 [{company_code}] {period}:
1. 会计政策变更: 本期无重大会计政策变更
2. 关联交易: 与关联方交易金额 50 亿元
3. 或有事项: 未决诉讼 3 起，预计负债 2 亿元
4. 承诺事项: 资本性承诺 100 亿元"""


@tool
def get_related_party_transactions(company_code: str, period: str) -> str:
    """
    获取关联方交易明细。

    Args:
        company_code: 上市公司代码
        period: 报告期

    Returns:
        关联交易明细
    """
    # TODO: 对接实际数据源
    return f"""关联交易 [{company_code}] {period}:
- 采购商品: 20亿元 (关联方A公司)
- 销售商品: 15亿元 (关联方B公司)
- 资金往来: 10亿元 (关联方C公司)"""


# ============================================================
# Knowledge Graph Tools
# ============================================================

@tool
def get_equity_structure(company_code: str) -> str:
    """
    获取股权结构信息。

    包括：实际控制人、一致行动人、股权质押情况等

    Args:
        company_code: 上市公司代码

    Returns:
        股权结构信息
    """
    # TODO: 对接实际数据源
    return f"""股权结构 [{company_code}]:
- 实际控制人: XX集团 (持股比例 25%)
- 第二大股东: XX投资 (持股比例 10%)
- 股权质押: 实控人质押比例 30%
- 一致行动人: 3家


股权穿透图:
XX集团 -> 25% -> 公司
XX投资 -> 10% -> 公司"""


@tool
def get_company_relations(company_code: str) -> str:
    """
    获取公司关系图谱。

    包括：对外投资、关联公司、高管兼职等

    Args:
        company_code: 上市公司代码

    Returns:
        公司关系图谱
    """
    # TODO: 对接实际数据源
    return f"""公司关系图谱 [{company_code}]:
对外投资:
- 子公司A (持股100%) - 金融业务
- 子公司B (持股80%) - 科技服务
- 联营公司C (持股30%) - 房地产

高管兼职网络:
- 董事长: 在3家公司兼任董事
- 总经理: 在2家公司兼任董事"""


# ============================================================
# Management Discussion Tools
# ============================================================

@tool
def get_mda_content(company_code: str, period: str) -> str:
    """
    获取管理层讨论与分析(MD&A)内容。

    包括：业务回顾、未来展望、风险因素等

    Args:
        company_code: 上市公司代码
        period: 报告期

    Returns:
        MD&A内容摘要
    """
    # TODO: 对接实际数据源
    return f"""管理层讨论与分析 [{company_code}] {period}:

【业务回顾】
本年度公司实现营业收入1500亿元，同比增长10%。净利润380亿元，同比增长8%。

【未来展望】
公司将继续深耕主营业务，积极布局新赛道，预计明年营业收入增长10%-15%。

【风险因素】
1. 宏观经济风险
2. 行业竞争加剧
3. 监管政策变化"""


@tool
def get_risk_factors(company_code: str) -> str:
    """
    获取公司面临的风险因素。

    Args:
        company_code: 上市公司代码

    Returns:
        风险因素列表
    """
    # TODO: 对接实际数据源
    return f"""风险因素 [{company_code}]:
1. 市场风险: 利率波动可能影响净息差
2. 信用风险: 贷款减值损失可能增加
3. 流动性风险: 需保持充足流动性
4. 操作风险: 信息安全管理"""


# ============================================================
# Industry Chain Tools
# ============================================================

@tool
def get_industry_position(company_code: str) -> str:
    """
    获取公司在产业链中的位置信息。

    Args:
        company_code: 上市公司代码

    Returns:
        产业链位置信息
    """
    # TODO: 对接实际数据源
    return f"""产业链位置 [{company_code}]:
- 产业链环节: 中游
- 行业: 银行业
- 市场地位: 股份制银行前列
- 市场份额: 约3%"""


@tool
def get_upstream_downstream(company_code: str) -> str:
    """
    获取上下游关系信息。

    包括：主要供应商、客户、议价能力等

    Args:
        company_code: 上市公司代码

    Returns:
        上下游关系信息
    """
    # TODO: 对接实际数据源
    return f"""上下游关系 [{company_code}]:

上游 (资金来源):
- 个人存款: 占比60%
- 企业存款: 占比30%
- 同业负债: 占比10%

下游 (资金运用):
- 企业贷款: 占比50%
- 个人贷款: 占比35%
- 投资业务: 占比15%"""


@tool
def get_competitors(company_code: str) -> str:
    """
    获取竞争对手信息。

    包括：主要竞争对手、市场份额对比等

    Args:
        company_code: 上市公司代码

    Returns:
        竞争对手信息
    """
    # TODO: 对接实际数据源
    return f"""竞争对手 [{company_code}]:
1. 招商银行 - 市场份额 4%
2. 兴业银行 - 市场份额 3.5%
3. 浦发银行 - 市场份额 3%

竞争优势:
- 零售业务转型领先
- 金融科技投入大
- 风险管理能力强"""


# ============================================================
# Report Generation Tools
# ============================================================

@tool
def save_report(content: str, filename: str, directory: str = "/reports/") -> str:
    """
    保存分析报告到文件。

    Args:
        content: 报告内容
        filename: 文件名
        directory: 目录路径

    Returns:
        保存结果
    """
    # 使用 deepagents 内置的文件系统工具会更好
    # 这里作为备选
    return f"报告已保存: {directory}{filename}"


# ============================================================
# Tool Collections by Category
# ============================================================

def get_company_tools():
    """获取公司信息相关工具"""
    return [search_company, get_company_info, get_report_list]


def get_financial_statement_tools():
    """获取财务报表相关工具"""
    return [
        get_balance_sheet,
        get_income_statement,
        get_cash_flow_statement,
        get_financial_ratios,
    ]


def get_notes_tools():
    """获取财务附注相关工具"""
    return [get_financial_notes, get_related_party_transactions]


def get_graph_tools():
    """获取知识图谱相关工具"""
    return [get_equity_structure, get_company_relations]


def get_management_tools():
    """获取管理层讨论相关工具"""
    return [get_mda_content, get_risk_factors]


def get_industry_tools():
    """获取产业链相关工具"""
    return [get_industry_position, get_upstream_downstream, get_competitors]


def get_all_data_tools():
    """获取所有数据工具"""
    return (
        get_company_tools() +
        get_financial_statement_tools() +
        get_notes_tools() +
        get_graph_tools() +
        get_management_tools() +
        get_industry_tools()
    )
