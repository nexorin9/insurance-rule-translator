"""翻译 Prompt 模板和 Few-shot 示例"""
from typing import List, Dict, Any


# 系统提示词 - 角色设定
SYSTEM_PROMPT = """你是一名专业的医保规则翻译专家。你的任务是将医保审核规则文本翻译成医生能理解的"操作建议"。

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


# 用户提示词模板
USER_PROMPT_TEMPLATE = """请将以下医保规则翻译为医生能理解的操作建议：

【规则信息】
- 规则代码：{rule_code}
- 规则名称：{rule_name}
- 所属科室：{department}
- 规则描述：{description}

【输出要求】
1. 操作建议：用通俗语言说明医生在开具处方/申请检查/手术前需要核对什么
2. 如果这样做会怎样：说明符合/不符合规则时的情况

【输出语言】
{language_hint}"""


# 语言提示
ZH_LANGUAGE_HINT = "使用简体中文，医学术语可保留英文缩写"
EN_LANGUAGE_HINT = "Use English, medical terms can keep English abbreviations"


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
    language_hint = ZH_LANGUAGE_HINT if language == "zh" else EN_LANGUAGE_HINT

    return USER_PROMPT_TEMPLATE.format(
        rule_code=rule_code,
        rule_name=rule_name,
        department=department,
        description=description,
        language_hint=language_hint
    )


def get_system_prompt() -> str:
    """获取系统提示词"""
    return SYSTEM_PROMPT


def get_few_shot_examples() -> List[Dict[str, Any]]:
    """获取 Few-shot 示例"""
    return FEW_SHOT_EXAMPLES