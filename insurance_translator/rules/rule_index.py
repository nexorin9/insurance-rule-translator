"""医保规则索引和搜索模块 - 基于倒排索引的规则搜索"""
from dataclasses import dataclass, field
from typing import List, Dict, Set, Optional
from collections import defaultdict
import re
import importlib.util

# Load rule_parser directly to avoid sys.path pollution from other src packages
_current_dir = __file__.rsplit('/', 1)[0].rsplit('\\', 1)[0]
_rule_parser_path = f"{_current_dir}/rule_parser.py"
_spec = importlib.util.spec_from_file_location("rule_parser", _rule_parser_path)
_rule_parser_module = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_rule_parser_module)
Rule = _rule_parser_module.Rule


@dataclass
class RuleIndex:
    """规则倒排索引"""
    rules: List[Rule] = field(default_factory=list)
    # 倒排索引: word -> set of rule indices
    inverted_index: Dict[str, Set[int]] = field(default_factory=lambda: defaultdict(set))
    # 科室索引: department -> set of rule indices
    department_index: Dict[str, Set[int]] = field(default_factory=lambda: defaultdict(set))
    # 代码索引: code -> rule index
    code_index: Dict[str, int] = field(default_factory=dict)

    def _tokenize(self, text: str) -> List[str]:
        """将文本分词为可搜索的词条"""
        if not text:
            return []
        # 转小写，按非字母数字分割
        text = text.lower()
        # 保留中文词/英文词/数字
        tokens = re.findall(r'[\w\u4e00-\u9fff]+', text)
        return tokens

    def _index_rule(self, rule: Rule, index: int):
        """索引单条规则"""
        # 索引代码
        self.code_index[rule.code] = index

        # 索引科室
        if rule.department:
            self.department_index[rule.department].add(index)

        # 对各字段分词并建立倒排索引
        fields_to_index = [
            rule.code,
            rule.name,
            rule.description,
            rule.department,
        ]

        if rule.applicable_diagnosis:
            for diag in rule.applicable_diagnosis:
                fields_to_index.append(diag)

        if rule.applicable_procedures:
            for proc in rule.applicable_procedures:
                fields_to_index.append(proc)

        if rule.restricted_hospital_level:
            fields_to_index.append(rule.restricted_hospital_level)

        if rule.restricted_drug_category:
            fields_to_index.append(rule.restricted_drug_category)

        if rule.remarks:
            fields_to_index.append(rule.remarks)

        # 建立倒排索引
        for field_text in fields_to_index:
            tokens = self._tokenize(str(field_text))
            for token in tokens:
                self.inverted_index[token].add(index)

    def index_rules(self, rules: List[Rule]):
        """
        构建规则索引

        Args:
            rules: Rule 对象列表
        """
        self.rules = rules
        self.inverted_index.clear()
        self.department_index.clear()
        self.code_index.clear()

        for i, rule in enumerate(rules):
            self._index_rule(rule, i)

    def search(self, query: str, limit: int = 20) -> List[Rule]:
        """
        搜索规则

        Args:
            query: 搜索关键词
            limit: 返回结果上限

        Returns:
            匹配的 Rule 列表，按相关度排序
        """
        if not query or not query.strip():
            return []

        query_tokens = self._tokenize(query)
        if not query_tokens:
            return []

        # 统计每条规则匹配的词条数
        match_counts: Dict[int, int] = defaultdict(int)
        matched_rules: Set[int] = set()

        for token in query_tokens:
            # 精确匹配
            if token in self.inverted_index:
                for rule_idx in self.inverted_index[token]:
                    matched_rules.add(rule_idx)
                    match_counts[rule_idx] += 1
            # 前缀匹配（以查询词开头）
            for indexed_token in self.inverted_index:
                if indexed_token.startswith(token) or token.startswith(indexed_token):
                    for rule_idx in self.inverted_index[indexed_token]:
                        matched_rules.add(rule_idx)
                        match_counts[rule_idx] += 1

        # 按匹配次数排序
        sorted_indices = sorted(matched_rules, key=lambda i: match_counts[i], reverse=True)

        # 返回结果（限制数量）
        return [self.rules[i] for i in sorted_indices[:limit]]

    def filter_by_department(self, department: str) -> List[Rule]:
        """
        按科室筛选规则

        Args:
            department: 科室名称

        Returns:
            该科室下的所有规则
        """
        if not department:
            return []

        department = department.strip()
        # 精确匹配科室名
        indices = self.department_index.get(department, set())

        # 如果没找到，尝试模糊匹配（科室名包含查询词）
        if not indices:
            for dept, indices_set in self.department_index.items():
                if department in dept or dept in department:
                    indices = indices_set
                    break

        return [self.rules[i] for i in indices]

    def get_rule_by_code(self, code: str) -> Optional[Rule]:
        """
        根据代码获取规则

        Args:
            code: 规则代码

        Returns:
            匹配的 Rule 或 None
        """
        if not code:
            return None
        index = self.code_index.get(code)
        if index is not None:
            return self.rules[index]
        return None

    def get_all_departments(self) -> List[str]:
        """
        获取所有科室列表

        Returns:
            科室名称列表（按名称排序）
        """
        return sorted(self.department_index.keys())