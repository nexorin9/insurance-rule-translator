"""LLM 翻译引擎 - 支持多 provider 的翻译接口"""
from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Optional, Dict, Any, List

from ..rules.rule_parser import Rule


@dataclass
class TranslationResult:
    """翻译结果数据模型"""
    rule_code: str
    original_summary: str  # 规则原文摘要
    operation_advice: str  # 医生能理解的操作建议
    what_if_explanation: str  # "如果这样做会怎样"的说明
    department: str  # 科室
    language: str = "zh"  # 目标语言

    def to_dict(self) -> Dict[str, Any]:
        return {
            'rule_code': self.rule_code,
            'original_summary': self.original_summary,
            'operation_advice': self.operation_advice,
            'what_if_explanation': self.what_if_explanation,
            'department': self.department,
            'language': self.language,
        }


class LLMTranslatorABC(ABC):
    """LLM 翻译器抽象基类"""

    @abstractmethod
    def translate_rule(self, rule: Rule, context: Optional[Dict[str, Any]] = None) -> TranslationResult:
        """
        翻译单条规则

        Args:
            rule: 规则对象
            context: 额外上下文（可包含 language 等参数）

        Returns:
            TranslationResult 翻译结果
        """
        pass

    @abstractmethod
    def batch_translate(self, rules: List[Rule], context: Optional[Dict[str, Any]] = None) -> List[TranslationResult]:
        """
        批量翻译规则

        Args:
            rules: 规则列表
            context: 额外上下文

        Returns:
            TranslationResult 列表
        """
        pass


class MockTranslator(LLMTranslatorABC):
    """
    Mock 翻译器 - 输出预设的高质量翻译结果

    用于无真实 API key 时的本地开发和测试
    """

    # 预设翻译结果模板（按科室分组）
    PRESET_TRANSLATIONS: Dict[str, Dict[str, TranslationResult]] = {
        "心内科": {
            "CARD-001": TranslationResult(
                rule_code="CARD-001",
                original_summary="氯吡格雷在急性冠脉综合征患者中，限二级以上医疗机构使用",
                operation_advice="【操作建议】为急性冠脉综合征患者开具氯吡格雷时，请确认医院级别为二级及以上。社区医院无法处方该药。",
                what_if_explanation="【如果这样做会怎样】若在一级医院（如社区卫生服务中心）开具该药，医保将拒绝支付，患者需自费。操作前请核实医院级别。",
                department="心内科"
            ),
            "CARD-002": TranslationResult(
                rule_code="CARD-002",
                original_summary="替格瑞洛限急性冠脉综合征患者，急性期使用不超过12个月",
                operation_advice="【操作建议】替格瑞洛仅用于急性冠脉综合征急性期，疗程不超过12个月。超过12个月需重新评估适应证。",
                what_if_explanation="【如果这样做会怎样】若为稳定性冠心病患者长期使用（超过12个月），医保将拒绝支付。建议改为氯吡格雷或调整治疗方案。",
                department="心内科"
            ),
        },
        "神经内科": {
            "NEUR-001": TranslationResult(
                rule_code="NEUR-001",
                original_summary="阿司匹林用于心脑血管疾病二级预防，无特殊限制",
                operation_advice="【操作建议】阿司匹林用于心脑血管疾病二级预防时，无特殊限制，符合医保报销范围。",
                what_if_explanation="【如果这样做会怎样】阿司匹林在常规剂量范围内用于二级预防，可正常医保报销。注意避免超剂量处方。",
                department="神经内科"
            ),
            "NEUR-002": TranslationResult(
                rule_code="NEUR-002",
                original_summary="丁苯酞软胶囊限新发脑梗死患者，支付不超过20天用量",
                operation_advice="【操作建议】丁苯酞用于急性脑梗死时，医保报销限20天用量。需在病程记录中明确标注「新发脑梗死」。",
                what_if_explanation="【如果这样做会怎样】若为陈旧性脑梗死（超过6个月）或用量超过20天，医保将拒绝支付。建议核实患者发病时间。",
                department="神经内科"
            ),
        },
        "骨科": {
            "ORTH-001": TranslationResult(
                rule_code="ORTH-001",
                original_summary="人工关节置换术限股骨头坏死、骨关节炎等适应证",
                operation_advice="【操作建议】人工关节置换需满足：股骨头坏死（Ficat III-IV期）、严重骨关节炎（Kellgren-Lawrence III-IV级）、类风湿性关节炎等。术前需完善影像学检查。",
                what_if_explanation="【如果这样做会怎样】若为早期骨关节炎或非适应证患者行关节置换，医保将拒绝支付，并可能触发飞行检查。",
                department="骨科"
            ),
            "ORTH-002": TranslationResult(
                rule_code="ORTH-002",
                original_summary="椎体成形术限骨质疏松性椎体压缩骨折",
                operation_advice="【操作建议】椎体成形术医保报销限于骨质疏松性压缩骨折。外伤性骨折、转移瘤导致的病理性骨折不在报销范围。",
                what_if_explanation="【如果这样做会怎样】若为外伤导致的椎体骨折行椎体成形术，医保不予报销。建议在病历中明确骨质疏松诊断依据。",
                department="骨科"
            ),
        },
        "普外科": {
            "SURG-001": TranslationResult(
                rule_code="SURG-001",
                original_summary="腹腔镜胆囊切除术限胆囊结石伴慢性胆囊炎等适应证",
                operation_advice="【操作建议】腹腔镜胆囊切除术需满足：胆囊结石伴慢性胆囊炎、胆囊息肉≥1cm、胆囊结石嵌顿等适应证。无症状胆囊结石不在手术指征。",
                what_if_explanation="【如果这样做会怎样】若为单纯无症状胆囊结石行手术，医保将拒绝支付。建议先尝试保守治疗，定期复查。",
                department="普外科"
            ),
            "SURG-002": TranslationResult(
                rule_code="SURG-002",
                original_summary="阑尾炎手术无特殊限制，符合急诊手术指征即可",
                operation_advice="【操作建议】阑尾炎手术（开腹或腹腔镜）均在医保报销范围，急诊手术无特殊限制。",
                what_if_explanation="【如果这样做会怎样】阑尾炎手术医保可正常报销。若为无并发症单纯性阑尾炎，腹腔镜与开腹手术均在报销范围。",
                department="普外科"
            ),
        },
        "肿瘤科": {
            "ONCO-001": TranslationResult(
                rule_code="ONCO-001",
                original_summary="吉非替尼限 EGFR 基因突变阳性的非小细胞肺癌二线治疗",
                operation_advice="【操作建议】吉非替尼（易瑞沙）医保报销需满足：EGFR 基因突变阳性的非小细胞肺癌，且为一线化疗失败后的二线治疗。使用前需完成基因检测。",
                what_if_explanation="【如果这样做会怎样】若为 EGFR 突变阴性或一线使用吉非替尼，医保将拒绝支付。建议先做基因检测，明确突变状态。",
                department="肿瘤科"
            ),
            "ONCO-002": TranslationResult(
                rule_code="ONCO-002",
                original_summary="曲妥珠单抗限 HER2 阳性乳腺癌辅助治疗，支付不超过12个月",
                operation_advice="【操作建议】曲妥珠单抗（赫赛汀）用于 HER2 阳性乳腺癌辅助治疗时，医保报销累计不超过12个月。需在病历中记录 HER2 检测结果。",
                what_if_explanation="【如果这样做会怎样】若 HER2 阴性或用药超过12个月，医保拒绝支付。建议用药前确认 HER2 状态，定期评估疗效。",
                department="肿瘤科"
            ),
        },
    }

    def __init__(self):
        """初始化 Mock 翻译器"""
        self._init_preset_translations()

    def _init_preset_translations(self):
        """用规则 YAML 数据中的通用翻译模板初始化"""
        # 中文通用预设模板（用于未明确预设的规则）
        self.generic_template_zh = TranslationResult(
            rule_code="",
            original_summary="",
            operation_advice="【操作建议】该规则涉及的限制条件需在处方和病历中明确标注。请核实患者情况是否符合适应证要求。",
            what_if_explanation="【如果这样做会怎样】若不符合规则限制条件，医保将拒绝支付。建议在开立医嘱前核对规则要求。",
            department="",
            language="zh"
        )
        # 英文通用预设模板
        self.generic_template_en = TranslationResult(
            rule_code="",
            original_summary="",
            operation_advice="【Actionable Advice】This rule's restrictions need to be clearly documented in prescriptions and medical records. Please verify if the patient's condition meets the indication requirements.",
            what_if_explanation="【What Happens If I Do This】If the rule restrictions are not met, insurance will reject payment. It is recommended to verify the rule requirements before issuing orders.",
            department="",
            language="en"
        )

    def _generate_translation(self, rule: Rule, language: str = "zh") -> TranslationResult:
        """根据规则内容生成翻译"""
        is_english = language == "en"

        # 尝试匹配预设翻译
        if rule.department in self.PRESET_TRANSLATIONS:
            dept_translations = self.PRESET_TRANSLATIONS[rule.department]
            if rule.code in dept_translations:
                translation = dept_translations[rule.code]
                # 返回英文版（如果需要）
                if is_english:
                    en_translation = TranslationResult(
                        rule_code=translation.rule_code,
                        original_summary=translation.original_summary,
                        operation_advice=translation.operation_advice.replace("【操作建议】", "【Actionable Advice】").replace("【如果这样做会怎样】", "【What Happens If I Do This】"),
                        what_if_explanation=translation.what_if_explanation,
                        department=translation.department,
                        language="en"
                    )
                    return en_translation
                return translation

        # 生成通用翻译
        summary = rule.description[:100] + "..." if len(rule.description) > 100 else rule.description

        if is_english:
            advice_parts = []
            if rule.restricted_hospital_level:
                advice_parts.append(f"Limited to {rule.restricted_hospital_level} hospitals")
            if rule.max_days:
                advice_parts.append(f"Payment limited to {rule.max_days} days usage")
            if rule.restricted_drug_category:
                advice_parts.append(f"Involves {rule.restricted_drug_category} category drugs")

            operation_advice = self.generic_template_en.operation_advice
            if advice_parts:
                advice_str = "; ".join(advice_parts)
                operation_advice = f"【Actionable Advice】{advice_str}. " + self.generic_template_en.operation_advice.replace("【Actionable Advice】", "")

            what_if_parts = []
            if rule.restricted_hospital_level:
                what_if_parts.append(f"used at hospitals below {rule.restricted_hospital_level}")
            if rule.max_days:
                what_if_parts.append(f"usage exceeds {rule.max_days} days")
            if rule.restricted_drug_category:
                what_if_parts.append(f"using non-restricted category drugs")

            what_if_explanation = self.generic_template_en.what_if_explanation
            if what_if_parts:
                what_if_str = " or ".join(what_if_parts)
                what_if_explanation = f"【What Happens If I Do This】If {what_if_str}, insurance will reject payment. Please verify the restrictions before proceeding."

            return TranslationResult(
                rule_code=rule.code,
                original_summary=summary,
                operation_advice=operation_advice,
                what_if_explanation=what_if_explanation,
                department=rule.department,
                language="en"
            )
        else:
            # 中文版本
            advice_parts = []
            if rule.restricted_hospital_level:
                advice_parts.append(f"限{rule.restricted_hospital_level}医院使用")
            if rule.max_days:
                advice_parts.append(f"支付不超过{rule.max_days}天用量")
            if rule.restricted_drug_category:
                advice_parts.append(f"涉及{rule.restricted_drug_category}类药品")

            operation_advice = self.generic_template_zh.operation_advice
            if advice_parts:
                operation_advice = f"【操作建议】{'; '.join(advice_parts)}。" + self.generic_template_zh.operation_advice.replace("【操作建议】", "")

            what_if_parts = []
            if rule.restricted_hospital_level:
                what_if_parts.append(f"在{rule.restricted_hospital_level}以下医院使用")
            if rule.max_days:
                what_if_parts.append(f"用量超过{rule.max_days}天")
            if rule.restricted_drug_category:
                what_if_parts.append(f"使用非限制类别药品")

            what_if_explanation = self.generic_template_zh.what_if_explanation
            if what_if_parts:
                what_if_explanation = f"【如果这样做会怎样】若{'或'.join(what_if_parts)}，医保将拒绝支付。请在操作前核对限制条件。"

            return TranslationResult(
                rule_code=rule.code,
                original_summary=summary,
                operation_advice=operation_advice,
                what_if_explanation=what_if_explanation,
                department=rule.department,
                language="zh"
            )

    def translate_rule(self, rule: Rule, context: Optional[Dict[str, Any]] = None) -> TranslationResult:
        """翻译单条规则"""
        context = context or {}
        language = context.get('language', 'zh')

        translation = self._generate_translation(rule, language)
        translation.language = language

        return translation

    def batch_translate(self, rules: List[Rule], context: Optional[Dict[str, Any]] = None) -> List[TranslationResult]:
        """批量翻译规则"""
        return [self.translate_rule(rule, context) for rule in rules]


class OpenAITranslator(LLMTranslatorABC):
    """
    OpenAI 翻译器 - 调用 OpenAI API 进行翻译

    需要设置环境变量 OPENAI_API_KEY
    """

    def __init__(self, model: str = "gpt-3.5-turbo"):
        """
        初始化 OpenAI 翻译器

        Args:
            model: OpenAI 模型名称
        """
        self.model = model
        self.api_key = None  # 需通过 set_api_key 设置

    def set_api_key(self, api_key: str):
        """设置 API key"""
        self.api_key = api_key

    def translate_rule(self, rule: Rule, context: Optional[Dict[str, Any]] = None) -> TranslationResult:
        """
        调用 OpenAI API 翻译规则

        注意：当前为预留实现，需配置真实 API key
        """
        # TODO: 实现真实的 OpenAI API 调用
        # 临时返回 Mock 结果
        mock = MockTranslator()
        return mock.translate_rule(rule, context)

    def batch_translate(self, rules: List[Rule], context: Optional[Dict[str, Any]] = None) -> List[TranslationResult]:
        """批量翻译"""
        return [self.translate_rule(rule, context) for rule in rules]


class AnthropicTranslator(LLMTranslatorABC):
    """
    Anthropic 翻译器 - 调用 Anthropic Claude API 进行翻译

    需要设置环境变量 ANTHROPIC_API_KEY
    """

    def __init__(self, model: str = "claude-3-sonnet-20240229"):
        self.model = model
        self.api_key = None

    def set_api_key(self, api_key: str):
        self.api_key = api_key

    def translate_rule(self, rule: Rule, context: Optional[Dict[str, Any]] = None) -> TranslationResult:
        # TODO: 实现真实的 Anthropic API 调用
        mock = MockTranslator()
        return mock.translate_rule(rule, context)

    def batch_translate(self, rules: List[Rule], context: Optional[Dict[str, Any]] = None) -> List[TranslationResult]:
        return [self.translate_rule(rule, context) for rule in rules]


def create_translator(provider: str = "mock", **kwargs) -> LLMTranslatorABC:
    """
    工厂函数：创建翻译器实例

    Args:
        provider: 提供商名称 ("mock", "openai", "anthropic")
        **kwargs: 传递给翻译器的额外参数

    Returns:
        LLMTranslatorABC 实例
    """
    translators = {
        "mock": MockTranslator,
        "openai": OpenAITranslator,
        "anthropic": AnthropicTranslator,
    }

    if provider not in translators:
        raise ValueError(f"不支持的翻译器 provider: {provider}，可用: {list(translators.keys())}")

    return translators[provider](**kwargs)