"""测试规则解析引擎"""
import pytest
import sys
from pathlib import Path

# 添加 src 路径以便导入
sys.path.insert(0, str(Path(__file__).parent.parent / 'src'))

from rules.rule_parser import RuleParser, Rule


class TestRuleParser:
    """测试 RuleParser 类"""

    def test_load_rules(self):
        """测试加载规则"""
        rules = RuleParser.load_rules('data/insurance_rules.yaml')
        assert len(rules) >= 30, "应该至少加载 30 条规则"
        assert all(hasattr(r, 'code') for r in rules), "每条规则应有 code 属性"
        assert all(hasattr(r, 'name') for r in rules), "每条规则应有 name 属性"
        assert all(hasattr(r, 'department') for r in rules), "每条规则应有 department 属性"

    def test_rule_dataclass(self):
        """测试 Rule 数据类"""
        rule = Rule(
            code="TEST-001",
            name="测试规则",
            description="这是一个测试规则",
            department="测试科室",
            applicable_diagnosis=["测试诊断1", "测试诊断2"],
            restricted_hospital_level="三级",
            max_days=30,
        )
        assert rule.code == "TEST-001"
        assert rule.name == "测试规则"
        assert rule.department == "测试科室"
        assert len(rule.applicable_diagnosis) == 2

    def test_get_rule_by_code(self):
        """测试按规则代码查找"""
        rules = RuleParser.load_rules('data/insurance_rules.yaml')
        rule = RuleParser.get_rule_by_code(rules, "CARDIO-001")
        assert rule is not None, "应该找到 CARDIO-001 规则"
        assert rule.code == "CARDIO-001"
        assert "冠脉支架" in rule.name

    def test_get_rule_by_code_not_found(self):
        """测试查找不存在的规则"""
        rules = RuleParser.load_rules('data/insurance_rules.yaml')
        rule = RuleParser.get_rule_by_code(rules, "NONEXISTENT-999")
        assert rule is None, "不存在的规则应返回 None"

    def test_filter_by_department(self):
        """测试按科室筛选"""
        rules = RuleParser.load_rules('data/insurance_rules.yaml')
        cardio_rules = RuleParser.filter_by_department(rules, "心内科")
        assert len(cardio_rules) > 0, "心内科应有规则"
        assert all(r.department == "心内科" for r in cardio_rules), "筛选结果科室应一致"

    def test_get_departments(self):
        """测试获取科室列表"""
        rules = RuleParser.load_rules('data/insurance_rules.yaml')
        departments = RuleParser.get_departments(rules)
        assert len(departments) >= 5, "应该至少覆盖 5 个常见科室"
        assert "心内科" in departments, "应包含心内科"
        assert "神经内科" in departments, "应包含神经内科"

    def test_rule_to_dict(self):
        """测试 Rule 转换为字典"""
        rule = Rule(
            code="TEST-002",
            name="测试规则2",
            description="描述",
            department="科室",
        )
        d = rule.to_dict()
        assert isinstance(d, dict), "to_dict 应返回字典"
        assert d['code'] == "TEST-002"
        assert d['name'] == "测试规则2"


if __name__ == '__main__':
    pytest.main([__file__, '-v'])