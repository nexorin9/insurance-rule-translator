"""医保规则索引模块测试"""
import pytest
from src.rules.rule_index import RuleIndex
from src.rules.rule_parser import Rule


@pytest.fixture
def sample_rules():
    """创建示例规则数据"""
    return [
        Rule(
            code="CARDIO-001",
            name="冠脉支架置入术（DES）医保支付限定",
            description="药物洗脱支架（DES）仅限于冠状动脉狭窄≥70%且伴有心绞痛症状或功能学检查阳性患者。",
            department="心内科",
            applicable_diagnosis=["冠状动脉粥样硬化性心脏病"],
            applicable_procedures=["经皮冠状动脉支架置入术"],
            restricted_hospital_level="三级",
            restricted_drug_category="药物洗脱支架",
            max_days=None,
            remarks="需提供冠脉造影结果"
        ),
        Rule(
            code="CARDIO-002",
            name="永久起搏器安置术医保支付限定",
            description="永久起搏器安置需满足病态窦房结综合征等条件。",
            department="心内科",
            applicable_diagnosis=["病态窦房结综合征"],
            applicable_procedures=["永久起搏器安置术"],
            restricted_hospital_level="二级及以上",
            restricted_drug_category="永久起搏器",
            max_days=None,
            remarks="临时起搏器不纳入"
        ),
        Rule(
            code="NEURO-001",
            name="急性缺血性脑卒中静脉溶栓支付限定",
            description="阿替普酶（rt-PA）静脉溶栓限于发病4.5小时内的急性缺血性脑卒中患者。",
            department="神经内科",
            applicable_diagnosis=["急性缺血性脑卒中"],
            applicable_procedures=["阿替普酶静脉溶栓"],
            restricted_hospital_level="二级及以上",
            restricted_drug_category="阿替普酶",
            max_days=None,
            remarks="超窗患者需审批"
        ),
    ]


@pytest.fixture
def rule_index(sample_rules):
    """创建已建立索引的RuleIndex对象"""
    index = RuleIndex()
    index.index_rules(sample_rules)
    return index


def test_index_rules(rule_index, sample_rules):
    """测试规则索引构建"""
    assert len(rule_index.rules) == 3
    assert rule_index.get_rule_by_code("CARDIO-001") is not None
    assert rule_index.get_rule_by_code("INVALID") is None


def test_search_by_name(rule_index):
    """测试按名称搜索"""
    results = rule_index.search("支架")
    assert len(results) >= 1
    assert any(r.code == "CARDIO-001" for r in results)


def test_search_by_department(rule_index):
    """测试按科室搜索"""
    results = rule_index.search("心内科")
    assert len(results) >= 2
    assert all(r.department == "心内科" for r in results)


def test_search_by_keyword(rule_index):
    """测试关键词搜索"""
    results = rule_index.search("冠脉")
    assert len(results) >= 1
    assert results[0].code == "CARDIO-001"


def test_filter_by_department(rule_index):
    """测试按科室筛选"""
    results = rule_index.filter_by_department("心内科")
    assert len(results) == 2
    assert all(r.department == "心内科" for r in results)


def test_filter_by_department_fuzzy(rule_index):
    """测试科室模糊匹配"""
    results = rule_index.filter_by_department("心内")
    assert len(results) == 2


def test_get_all_departments(rule_index):
    """测试获取所有科室"""
    depts = rule_index.get_all_departments()
    assert "心内科" in depts
    assert "神经内科" in depts


def test_search_limit(rule_index):
    """测试搜索结果限制"""
    results = rule_index.search("心内科", limit=1)
    assert len(results) == 1


def test_empty_query(rule_index):
    """测试空查询"""
    results = rule_index.search("")
    assert len(results) == 0

    results = rule_index.search("   ")
    assert len(results) == 0


def test_no_match(rule_index):
    """测试无匹配结果"""
    results = rule_index.search("不存在的关键词xyz")
    assert len(results) == 0


def test_get_rule_by_code(rule_index):
    """测试按代码获取规则"""
    rule = rule_index.get_rule_by_code("CARDIO-001")
    assert rule is not None
    assert rule.code == "CARDIO-001"
    assert rule.name == "冠脉支架置入术（DES）医保支付限定"


def test_tokenize():
    """测试分词功能"""
    index = RuleIndex()
    tokens = index._tokenize("冠脉支架置入术")
    assert "冠脉" in tokens
    assert "支架" in tokens
    assert "置入" in tokens


if __name__ == "__main__":
    pytest.main([__file__, "-v"])