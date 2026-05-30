"""测试 LLM 翻译引擎"""
import sys
sys.path.insert(0, '.')

from insurance_translator.llm.translator import MockTranslator, create_translator
from insurance_translator.rules.rule_parser import Rule


def test_mock_translator_basic():
    """测试 Mock 翻译器基本功能"""
    translator = MockTranslator()

    rule = Rule(
        code="TEST-001",
        name="测试规则",
        description="测试规则描述",
        department="心内科",
        restricted_hospital_level="二级以上",
        max_days=30
    )

    result = translator.translate_rule(rule)

    assert result.rule_code == "TEST-001"
    assert result.operation_advice
    assert result.what_if_explanation
    assert result.department == "心内科"
    print("✓ Mock 翻译器基本功能测试通过")


def test_mock_translator_preset():
    """测试 Mock 翻译器预设翻译"""
    translator = MockTranslator()

    rule = Rule(
        code="CARD-001",
        name="氯吡格雷使用限制",
        description="氯吡格雷在急性冠脉综合征患者中，限二级以上医疗机构使用",
        department="心内科"
    )

    result = translator.translate_rule(rule)

    assert result.rule_code == "CARD-001"
    assert "急性冠脉综合征" in result.original_summary or "氯吡格雷" in result.original_summary
    assert "二级" in result.operation_advice or "社区医院" in result.operation_advice
    print("✓ Mock 翻译器预设翻译测试通过")


def test_batch_translate():
    """测试批量翻译"""
    translator = MockTranslator()

    rules = [
        Rule(code="CARD-001", name="规则1", description="描述1", department="心内科"),
        Rule(code="NEUR-001", name="规则2", description="描述2", department="神经内科"),
        Rule(code="ORTH-001", name="规则3", description="描述3", department="骨科"),
    ]

    results = translator.batch_translate(rules)

    assert len(results) == 3
    assert all(r.rule_code for r in results)
    assert all(r.operation_advice for r in results)
    print("✓ 批量翻译测试通过")


def test_create_translator():
    """测试工厂函数"""
    mock_translator = create_translator("mock")
    assert isinstance(mock_translator, MockTranslator)

    openai_translator = create_translator("openai")
    assert openai_translator is not None

    anthropic_translator = create_translator("anthropic")
    assert anthropic_translator is not None
    print("✓ 翻译器工厂函数测试通过")


def test_translation_result_to_dict():
    """测试翻译结果序列化"""
    from insurance_translator.llm.translator import TranslationResult

    result = TranslationResult(
        rule_code="TEST-001",
        original_summary="测试摘要",
        operation_advice="测试建议",
        what_if_explanation="测试说明",
        department="测试科室"
    )

    d = result.to_dict()
    assert d['rule_code'] == "TEST-001"
    assert d['operation_advice'] == "测试建议"
    print("✓ 翻译结果序列化测试通过")


if __name__ == "__main__":
    print("运行 LLM 翻译引擎测试...")
    test_mock_translator_basic()
    test_mock_translator_preset()
    test_batch_translate()
    test_create_translator()
    test_translation_result_to_dict()
    print("\n所有测试通过！")