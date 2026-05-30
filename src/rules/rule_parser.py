"""医保规则解析引擎 - 解析 YAML 格式的医保规则"""
from dataclasses import dataclass, field
from typing import List, Optional, Dict, Any
import yaml
from pathlib import Path


@dataclass
class Rule:
    """医保规则数据模型"""
    code: str
    name: str
    description: str
    department: str
    applicable_diagnosis: Optional[List[str]] = None
    applicable_procedures: Optional[List[str]] = None
    restricted_hospital_level: Optional[str] = None
    restricted_drug_category: Optional[str] = None
    max_days: Optional[int] = None
    remarks: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return {
            'code': self.code,
            'name': self.name,
            'description': self.description,
            'department': self.department,
            'applicable_diagnosis': self.applicable_diagnosis,
            'applicable_procedures': self.applicable_procedures,
            'restricted_hospital_level': self.restricted_hospital_level,
            'restricted_drug_category': self.restricted_drug_category,
            'max_days': self.max_days,
            'remarks': self.remarks,
        }


class RuleParser:
    """规则解析器 - 加载和解析 YAML 规则文件"""

    @staticmethod
    def load_rules(file_path: str) -> List[Rule]:
        """
        从 YAML 文件加载规则

        Args:
            file_path: YAML 文件路径

        Returns:
            Rule 对象列表
        """
        path = Path(file_path)
        if not path.exists():
            raise FileNotFoundError(f"规则文件不存在: {file_path}")

        with open(path, 'r', encoding='utf-8') as f:
            data = yaml.safe_load(f)

        if not data or 'rules' not in data:
            raise ValueError(f"规则文件格式错误，缺少 'rules' 节点: {file_path}")

        rules = []
        for rule_data in data['rules']:
            rule = Rule(
                code=rule_data.get('code', ''),
                name=rule_data.get('name', ''),
                description=rule_data.get('description', ''),
                department=rule_data.get('department', ''),
                applicable_diagnosis=rule_data.get('applicable_diagnosis'),
                applicable_procedures=rule_data.get('applicable_procedures'),
                restricted_hospital_level=rule_data.get('restricted_hospital_level'),
                restricted_drug_category=rule_data.get('restricted_drug_category'),
                max_days=rule_data.get('max_days'),
                remarks=rule_data.get('remarks'),
            )
            rules.append(rule)

        return rules

    @staticmethod
    def get_rule_by_code(rules: List[Rule], code: str) -> Optional[Rule]:
        """
        根据规则代码获取规则

        Args:
            rules: 规则列表
            code: 规则代码

        Returns:
            匹配的 Rule 或 None
        """
        for rule in rules:
            if rule.code == code:
                return rule
        return None

    @staticmethod
    def filter_by_department(rules: List[Rule], department: str) -> List[Rule]:
        """
        按科室筛选规则

        Args:
            rules: 规则列表
            department: 科室名称

        Returns:
            筛选后的规则列表
        """
        return [r for r in rules if r.department == department]

    @staticmethod
    def get_departments(rules: List[Rule]) -> List[str]:
        """
        获取所有科室列表

        Args:
            rules: 规则列表

        Returns:
            科室名称列表（去重）
        """
        departments = set(r.department for r in rules if r.department)
        return sorted(list(departments))