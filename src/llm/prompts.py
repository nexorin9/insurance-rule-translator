"""翻译 Prompt 模板和 Few-shot 示例"""
from typing import List, Dict, Any


# 系统提示词 - 角色设定（中文）
SYSTEM_PROMPT_ZH = """你是一名专业的医保规则翻译专家。你的任务是将医保审核规则文本翻译成医生能理解的"操作建议"。

【翻译原则】
1. 用语通俗易懂，避免法律/医保专业术语
2. 重点说明"应该怎么做"，而非"为什么被拒绝"
3. 使用中性、协助性语气，像给同事的提醒而非警告
4. 包含"如果这样做会怎样"的情景说明

【输出格式】
- 操作建议：医生能看懂的具体操作指引
- 情景说明：违反规则的后果和替代方案
- 语言风格：简洁、专业、友善

【禁止事项】
- 禁止使用"拒付"、"处罚"、"违规"等负面用语
- 禁止使用"控方"、"辩方"、"有罪推定"等律政隐喻
- 禁止做出诊断建议或治疗方案推荐
- 禁止承诺医保报销结果（只说明规则限制）"""

# 系统提示词 - 英文版
SYSTEM_PROMPT_EN = """You are a professional medical insurance rule translator. Your task is to translate medical insurance audit rules into "actionable advice" that doctors can understand.

【Translation Principles】
1. Use plain and understandable language, avoid legal/insurance jargon
2. Focus on "what to do" rather than "why it was rejected"
3. Use neutral, collaborative tone - like a reminder from a colleague, not a warning
4. Include "what happens if I do this" scenario explanations

【Output Format】
- Actionable Advice: Specific operational guidance doctors can follow
- Scenario Explanation: Consequences of non-compliance and alternative options
- Tone: Concise, professional, friendly

【Prohibitions】
- Do not use negative terms like "rejection", "penalty", "violation"
- Do not use legal metaphors like "prosecutor", "defense", "guilty verdict"
- Do not make diagnostic recommendations or treatment suggestions
- Do not promise insurance reimbursement outcomes (only explain rule limitations)"""


# 用户提示词模板（中文）
USER_PROMPT_TEMPLATE_ZH = """请将以下医保规则翻译为医生能理解的操作建议：

【规则信息】
- 规则代码：{rule_code}
- 规则名称：{rule_name}
- 所属科室：{department}
- 规则描述：{description}

【输出要求】
1. 操作建议：用通俗语言说明医生在开具处方/申请检查/手术前需要核对什么
2. 如果这样做会怎样：说明符合/不符合规则时的情况

【输出语言】
使用简体中文，医学术语可保留英文缩写"""

# 用户提示词模板（英文）
USER_PROMPT_TEMPLATE_EN = """Please translate the following medical insurance rule into actionable advice that doctors can understand:

【Rule Information】
- Rule Code: {rule_code}
- Rule Name: {rule_name}
- Department: {department}
- Rule Description: {description}

【Output Requirements】
1. Actionable Advice: Use plain language to explain what doctors need to verify before prescribing/order tests/surgery
2. What Happens If I Do This: Explain what happens when rules are followed or violated

【Output Language】
Use English, medical terms can keep English abbreviations"""


# 语言提示（复用常量）
ZH_LANGUAGE_HINT = "使用简体中文，医学术语可保留英文缩写"
EN_LANGUAGE_HINT = "Use English, medical terms can keep English abbreviations"


# 系统提示词 - 默认中文（向后兼容）
SYSTEM_PROMPT = SYSTEM_PROMPT_ZH

# 用户提示词模板 - 默认中文（向后兼容）
USER_PROMPT_TEMPLATE = USER_PROMPT_TEMPLATE_ZH


# Few-shot 示例（3个不同科室）
FEW_SHOT_EXAMPLES: List[Dict[str, Any]] = [
    {
        "department": "心内科",
        "input": {
            "rule_code": "CARD-001",
            "rule_name": "氯吡格雷使用限制",
            "description": "氯吡格雷在急性冠脉综合征患者中，限二级以上医疗机构使用"
        },
        "output": {
            "operation_advice": "【操作建议】为急性冠脉综合征患者开具氯吡格雷时，请确认医院级别为二级及以上。社区医院无法处方该药。",
            "what_if_explanation": "【如果这样做会怎样】若在一级医院（如社区卫生服务中心）开具该药，医保将拒绝支付，患者需自费。操作前请核实医院级别。"
        }
    },
    {
        "department": "骨科",
        "input": {
            "rule_code": "ORTH-001",
            "rule_name": "人工关节置换术适应证",
            "description": "人工关节置换术限股骨头坏死、骨关节炎等适应证"
        },
        "output": {
            "operation_advice": "【操作建议】人工关节置换需满足：股骨头坏死（Ficat III-IV期）、严重骨关节炎（Kellgren-Lawrence III-IV级）、类风湿性关节炎等。术前需完善影像学检查以确认分期。",
            "what_if_explanation": "【如果这样做会怎样】若为早期骨关节炎或非适应证患者行关节置换，医保将拒绝支付，并可能触发质控预警。建议严格把握手术指征。"
        }
    },
    {
        "department": "肿瘤科",
        "input": {
            "rule_code": "ONCO-001",
            "rule_name": "吉非替尼使用限制",
            "description": "吉非替尼限 EGFR 基因突变阳性的非小细胞肺癌二线治疗"
        },
        "output": {
            "operation_advice": "【操作建议】吉非替尼（易瑞沙）医保报销需满足：EGFR 基因突变阳性的非小细胞肺癌，且为一线化疗失败后的二线治疗。使用前需完成基因检测。",
            "what_if_explanation": "【如果这样做会怎样】若为 EGFR 突变阴性或一线使用吉非替尼，医保将拒绝支付。建议先做基因检测，明确突变状态后再决定用药方案。"
        }
    }
]


# English Few-shot examples
FEW_SHOT_EXAMPLES_EN: List[Dict[str, Any]] = [
    {
        "department": "Cardiology",
        "input": {
            "rule_code": "CARD-001",
            "rule_name": "Clopidogrel Usage Restriction",
            "description": "Clopidogrel for acute coronary syndrome patients, limited to secondary hospitals and above"
        },
        "output": {
            "operation_advice": "【Actionable Advice】When prescribing clopidogrel for acute coronary syndrome patients, verify the hospital level is secondary or above. Community hospitals cannot prescribe this medication.",
            "what_if_explanation": "【What Happens If I Do This】If prescribed at a primary hospital (community health center), insurance will reject payment and the patient must pay out of pocket. Please verify hospital level before prescribing."
        }
    },
    {
        "department": "Orthopedics",
        "input": {
            "rule_code": "ORTH-001",
            "rule_name": "Joint Replacement Surgery Indications",
            "description": "Joint replacement surgery limited to femoral head necrosis, osteoarthritis and other indications"
        },
        "output": {
            "operation_advice": "【Actionable Advice】Joint replacement requires: femoral head necrosis (Ficat III-IV), severe osteoarthritis (Kellgren-Lawrence III-IV), rheumatoid arthritis, etc. Pre-operative imaging is required to confirm staging.",
            "what_if_explanation": "【What Happens If I Do This】For early-stage osteoarthritis or non-indicated patients, insurance will reject payment and may trigger quality control alerts. Strict surgical indications are recommended."
        }
    },
    {
        "department": "Oncology",
        "input": {
            "rule_code": "ONCO-001",
            "rule_name": "Gefitinib Usage Restriction",
            "description": "Gefitinib limited to EGFR mutation-positive non-small cell lung cancer second-line treatment"
        },
        "output": {
            "operation_advice": "【Actionable Advice】Gefitinib (Iressa) insurance reimbursement requires: EGFR mutation-positive non-small cell lung cancer AND second-line treatment after first-line chemotherapy failure. Gene testing is required before use.",
            "what_if_explanation": "【What Happens If I Do This】For EGFR mutation-negative patients or first-line use of gefitinib, insurance will reject payment. Recommend gene testing first to confirm mutation status before deciding on medication."
        }
    }
]


def build_user_prompt(rule_code: str, rule_name: str, department: str,
                      description: str, language: str = "zh") -> str:
    """
    构建用户提示词

    Args:
        rule_code: 规则代码
        rule_name: 规则名称
        department: 科室
        description: 规则描述
        language: 目标语言 (zh/en)

    Returns:
        格式化的用户提示词
    """
    if language == "en":
        return USER_PROMPT_TEMPLATE_EN.format(
            rule_code=rule_code,
            rule_name=rule_name,
            department=department,
            description=description
        )
    return USER_PROMPT_TEMPLATE_ZH.format(
        rule_code=rule_code,
        rule_name=rule_name,
        department=department,
        description=description
    )


def get_system_prompt(language: str = "zh") -> str:
    """获取系统提示词"""
    if language == "en":
        return SYSTEM_PROMPT_EN
    return SYSTEM_PROMPT_ZH


def get_few_shot_examples(language: str = "zh") -> List[Dict[str, Any]]:
    """获取 Few-shot 示例"""
    if language == "en":
        return FEW_SHOT_EXAMPLES_EN
    return FEW_SHOT_EXAMPLES