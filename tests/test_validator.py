"""测试规则校验引擎"""
import sys
sys.path.insert(0, '.')

from insurance_translator.validator.rule_validator import RuleValidator, ValidationResult, ValidationViolation, ValidationLevel
from insurance_translator.llm.translator import TranslationResult
from insurance_translator.rules.rule_parser import Rule


def test_validator_hospital_level():
    """测试医院级别校验"""
    validator = RuleValidator()

    # 规则有级别限制，翻译中正确体现 -> 通过
    rule = Rule(
        code='CARD-001',
        name='氯吡格雷限制',
        description='限二级以上医院',
        department='心内科',
        restricted_hospital_level='二级以上'
    )
    translation = TranslationResult(
        rule_code='CARD-001',
        original_summary='限二级以上医院使用',
        operation_advice='为急性冠脉综合征患者开具氯吡格雷时，请确认医院级别为二级及以上。',
        what_if_explanation='若在一级医院开具该药，医保将拒绝支付。',
        department='心内科'
    )
    result = validator.validate_translation(rule, translation)
    assert result.is_valid == True
    print("✓ 医院级别校验（通过）")


def test_validator_hospital_level_violation():
    """测试医院级别校验违规"""
    validator = RuleValidator()

    # 规则有级别限制，翻译中未体现 -> 违规
    rule = Rule(
        code='CARD-001',
        name='氯吡格雷限制',
        description='限二级以上医院',
        department='心内科',
        restricted_hospital_level='二级以上'
    )
    translation = TranslationResult(
        rule_code='CARD-001',
        original_summary='限二级以上医院使用',
        operation_advice='氯吡格雷用于急性冠脉综合征患者。',
        what_if_explanation='用药请遵医嘱。',
        department='心内科'
    )
    result = validator.validate_translation(rule, translation)
    assert result.is_valid == False
    assert any(v.rule_type == 'hospital_level' for v in result.violations)
    print("✓ 医院级别校验（违规检测）")


def test_validator_max_days():
    """测试天数限制校验"""
    validator = RuleValidator()

    rule = Rule(
        code='NEUR-002',
        name='丁苯酞限制',
        description='支付不超过20天',
        department='神经内科',
        max_days=20
    )
    translation = TranslationResult(
        rule_code='NEUR-002',
        original_summary='支付不超过20天',
        operation_advice='丁苯酞用于急性脑梗死时，报销限20天用量。',
        what_if_explanation='若用量超过20天，医保拒绝支付。',
        department='神经内科'
    )
    result = validator.validate_translation(rule, translation)
    assert result.is_valid == True
    assert len(result.violations) == 0
    print("✓ 天数限制校验")


def test_validator_max_days_violation():
    """测试天数限制校验违规"""
    validator = RuleValidator()

    rule = Rule(
        code='NEUR-002',
        name='丁苯酞限制',
        description='支付不超过20天',
        department='神经内科',
        max_days=20
    )
    translation = TranslationResult(
        rule_code='NEUR-002',
        original_summary='支付不超过20天',
        operation_advice='丁苯酞用于急性脑梗死患者。',
        what_if_explanation='用药请遵医嘱。',
        department='神经内科'
    )
    result = validator.validate_translation(rule, translation)
    assert result.is_valid == False
    assert any(v.rule_type == 'days' for v in result.violations)
    print("✓ 天数限制校验（违规检测）")


def test_validation_result_to_dict():
    """测试校验结果序列化"""
    violation = ValidationViolation(
        rule_type="hospital_level",
        severity=ValidationLevel.VIOLATION,
        message="原规则要求【二级以上】",
        suggestion="在操作建议中明确说明"
    )
    result = ValidationResult(
        is_valid=False,
        violations=[violation],
        suggestions=["建议补充医院级别说明"]
    )

    d = result.to_dict()
    assert d['is_valid'] == False
    assert len(d['violations']) == 1
    assert d['violations'][0]['rule_type'] == 'hospital_level'
    print("✓ 校验结果序列化")


if __name__ == "__main__":
    print("运行规则校验引擎测试...")
    test_validator_hospital_level()
    test_validator_hospital_level_violation()
    test_validator_max_days()
    test_validator_max_days_violation()
    test_validation_result_to_dict()
    print("\n所有规则校验测试通过！")