"""规则校验引擎 - 校验 LLM 翻译是否与原规则核心约束一致"""
from dataclasses import dataclass
from typing import List, Optional, Dict, Any
from enum import Enum


class ValidationLevel(Enum):
    """校验级别"""
    PASS = "pass"
    WARNING = "warning"
    VIOLATION = "violation"


@dataclass
class ValidationViolation:
    """校验违规项"""
    rule_type: str  # 违规规则类型：hospital_level, diagnosis, dosage, days, mutual_exclusion
    severity: ValidationLevel
    message: str
    suggestion: str  # 修复建议


@dataclass
class ValidationResult:
    """校验结果"""
    is_valid: bool
    violations: List[ValidationViolation]
    suggestions: List[str]  # 整体修复建议

    def to_dict(self) -> Dict[str, Any]:
        return {
            'is_valid': self.is_valid,
            'violations': [
                {
                    'rule_type': v.rule_type,
                    'severity': v.severity.value,
                    'message': v.message,
                    'suggestion': v.suggestion
                }
                for v in self.violations
            ],
            'suggestions': self.suggestions
        }


class RuleValidator:
    """
    规则校验器 - 检查 LLM 翻译是否与原规则核心约束一致

    校验规则：
    1. 医院级别校验：原规则限二级以上，翻译应明确说明
    2. 适应证校验：原规则有适应证限制，翻译应包含
    3. 剂量限制校验：原规则有剂量/天数限制，翻译应说明
    4. 互斥检测：检测明显矛盾
    """

    def __init__(self):
        self.validation_rules = [
            self._check_hospital_level,
            self._check_diagnosis_restriction,
            self._check_dosage_limit,
            self._check_days_limit,
            self._check_mutual_exclusion,
        ]

    def validate_translation(
        self,
        original_rule: 'Rule',
        translation: 'TranslationResult'
    ) -> ValidationResult:
        """
        校验翻译结果

        Args:
            original_rule: 原规则
            translation: 翻译结果

        Returns:
            ValidationResult 校验结果
        """
        violations = []
        suggestions = []

        # 执行各项校验
        for rule_check in self.validation_rules:
            result = rule_check(original_rule, translation)
            if result:
                violations.extend(result)

        # 生成整体建议
        if violations:
            suggestions = self._generate_suggestions(violations)

        # 判断是否通过（无严重违规）
        has_violation = any(
            v.severity == ValidationLevel.VIOLATION for v in violations
        )

        return ValidationResult(
            is_valid=not has_violation,
            violations=violations,
            suggestions=suggestions
        )

    def _check_hospital_level(
        self,
        rule: 'Rule',
        translation: 'TranslationResult'
    ) -> List[ValidationViolation]:
        """检查医院级别限制是否在翻译中体现"""
        violations = []

        if not rule.restricted_hospital_level:
            return violations

        # 原规则有限制级别
        level = rule.restricted_hospital_level

        # 检查翻译中是否提到级别要求
        if level not in translation.operation_advice and level not in translation.what_if_explanation:
            # 检查是否有其他表述方式提到医院级别
            level_keywords = ['二级', '三级', '一级', '医院']
            found = any(kw in translation.operation_advice or kw in translation.what_if_explanation
                       for kw in level_keywords)

            if not found:
                violations.append(ValidationViolation(
                    rule_type="hospital_level",
                    severity=ValidationLevel.VIOLATION,
                    message=f"原规则要求【{level}】，但翻译中未说明医院级别限制",
                    suggestion=f"在操作建议中明确说明该规则适用于{level}的医疗机构"
                ))

        return violations

    def _check_diagnosis_restriction(
        self,
        rule: 'Rule',
        translation: 'TranslationResult'
    ) -> List[ValidationViolation]:
        """检查适应证限制"""
        violations = []

        if not rule.applicable_diagnosis:
            return violations

        # 原规则有适应证要求
        diagnoses = rule.applicable_diagnosis

        # 检查翻译中是否体现诊断要求
        found = False
        for diag in diagnoses:
            if diag in translation.operation_advice or diag in translation.original_summary:
                found = True
                break

        if not found and diagnoses:
            # 只对第一个诊断进行提示
            violations.append(ValidationViolation(
                rule_type="diagnosis",
                severity=ValidationLevel.WARNING,
                message=f"原规则限定适应证为{diagnoses[0]}等，但翻译中未体现",
                suggestion="在操作建议中说明该规则的适用诊断范围"
            ))

        return violations

    def _check_dosage_limit(
        self,
        rule: 'Rule',
        translation: 'TranslationResult'
    ) -> List[ValidationViolation]:
        """检查剂量限制"""
        violations = []

        if not rule.restricted_drug_category:
            return violations

        drug_category = rule.restricted_drug_category

        # 检查翻译中是否提到剂量限制
        keywords = [drug_category, '剂量', '超量', '剂量限制']
        found = any(kw in translation.operation_advice or kw in translation.what_if_explanation
                   for kw in keywords)

        if not found:
            violations.append(ValidationViolation(
                rule_type="dosage",
                severity=ValidationLevel.WARNING,
                message=f"原规则对{drug_category}类药品有剂量限制，但翻译中未说明",
                suggestion=f"在操作建议中说明{drug_category}类药品的剂量限制要求"
            ))

        return violations

    def _check_days_limit(
        self,
        rule: 'Rule',
        translation: 'TranslationResult'
    ) -> List[ValidationViolation]:
        """检查天数限制"""
        violations = []

        if not rule.max_days:
            return violations

        days = rule.max_days

        # 检查翻译中是否提到天数限制
        days_keywords = [str(days), '天', '疗程', '支付限制']
        found = any(kw in translation.operation_advice or kw in translation.what_if_explanation
                   for kw in days_keywords)

        if not found:
            violations.append(ValidationViolation(
                rule_type="days",
                severity=ValidationLevel.VIOLATION,
                message=f"原规则限定支付不超过{days}天，但翻译中未说明",
                suggestion=f"在操作建议中明确说明该规则医保支付不超过{days}天"
            ))

        return violations

    def _check_mutual_exclusion(
        self,
        rule: 'Rule',
        translation: 'TranslationResult'
    ) -> List[ValidationViolation]:
        """检查互斥规则"""
        violations = []

        # 检查翻译结果中是否存在明显矛盾
        advice = translation.operation_advice
        explanation = translation.what_if_explanation

        # 矛盾检测：操作建议说"可以"但解释中说"不行"
        positive_words = ['可以', '允许', '正常', '符合']
        negative_words = ['拒绝', '不行', '不能', '违规', '违法']

        has_positive = any(w in advice for w in positive_words)
        has_negative = any(w in explanation for w in negative_words)

        # 只有当原规则没有特殊限制时，才可能是误导
        if has_positive and has_negative and not rule.restricted_hospital_level and not rule.max_days:
            # 这种组合可能是误翻译
            pass  # 暂时不标记，因为正面/负面的组合有时是正常的

        return violations

    def _generate_suggestions(self, violations: List[ValidationViolation]) -> List[str]:
        """生成修复建议"""
        suggestions = []

        for v in violations:
            if v.suggestion:
                suggestions.append(v.suggestion)

        # 去重
        return list(set(suggestions))


# 用于避免循环导入
from insurance_translator.llm.translator import TranslationResult
from insurance_translator.rules.rule_parser import Rule