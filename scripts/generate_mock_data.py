#!/usr/bin/env python3
"""
生成医保规则模拟数据
生成 100 条规则，覆盖 10 个常见科室
"""

import yaml
import random
from pathlib import Path

# 科室定义
DEPARTMENTS = {
    "心内科": {
        "prefix": "CARDIO",
        "procedures": [
            "冠脉支架置入术", "永久起搏器安置术", "主动脉内球囊反搏术",
            "房间隔穿刺术", "左心耳封堵术", "射频消融术", "冠状动脉造影",
            "心包穿刺术", "深静脉穿刺置管术", "临时起搏器安置术"
        ],
        "diagnoses": [
            "冠状动脉粥样硬化性心脏病", "急性心肌梗死", "陈旧性心肌梗死",
            "病态窦房结综合征", "心房颤动", "室上性心动过速", "心力衰竭",
            "扩张型心肌病", "肥厚型心肌病", "肺动脉高压"
        ],
        "drugs": [
            "药物洗脱支架", "永久起搏器", "IABP耗材", "抗凝药物",
            "抗血小板药物", "他汀类药物", "β受体阻滞剂", "ACE抑制剂"
        ]
    },
    "神经内科": {
        "prefix": "NEURO",
        "procedures": [
            "阿替普酶静脉溶栓", "脑血管造影术", "颈动脉支架置入术",
            "椎动脉支架置入术", "颅内动脉瘤栓塞术", "脑室穿刺引流术",
            "腰椎穿刺术", "肌电图检查", "诱发电位检查", "经颅多普勒超声"
        ],
        "diagnoses": [
            "急性脑梗死", "短暂性脑缺血发作", "脑出血", "蛛网膜下腔出血",
            "癫痫", "帕金森病", "重症肌无力", "急性脊髓炎", "多发性硬化", "脑炎"
        ],
        "drugs": [
            "阿替普酶", " rt-PA", "氯吡格雷", "阿司匹林", "华法林",
            "新型口服抗凝药", "甘露醇", "地塞米松", "免疫球蛋白"
        ]
    },
    "骨科": {
        "prefix": "ORTHO",
        "procedures": [
            "人工髋关节置换术", "人工膝关节置换术", "脊柱内固定术",
            "椎体成形术", "关节镜手术", "骨折内固定术", "骨髓穿刺术",
            "软组织肿瘤切除术", "截肢术", "植骨术"
        ],
        "diagnoses": [
            "股骨颈骨折", "膝关节骨关节炎", "腰椎间盘突出症", "脊柱骨折",
            "先天性髋关节脱位", "骨肿瘤", "软组织损伤", "肩周炎", "腱鞘炎", "骨质疏松"
        ],
        "drugs": [
            "人工关节", "骨水泥", "内固定材料", "脊柱内固定系统",
            "关节镜耗材", "抗骨质疏松药物", "镇痛药物", "抗生素"
        ]
    },
    "普外科": {
        "prefix": "GENSRG",
        "procedures": [
            "腹腔镜胆囊切除术", "阑尾切除术", "腹股沟疝修补术", "甲状腺切除术",
            "乳腺改良根治术", "胃癌根治术", "结直肠癌根治术", "肝切除术",
            "胆总管探查术", "胰十二指肠切除术"
        ],
        "diagnoses": [
            "胆囊结石", "急性阑尾炎", "腹股沟疝", "甲状腺癌", "乳腺癌",
            "胃癌", "结直肠癌", "肝癌", "胆管癌", "胰腺癌"
        ],
        "drugs": [
            "腹腔镜耗材", "止血材料", "吻合器", "缝合线",
            "化疗药物", "靶向药物", "免疫治疗药物", "营养支持液"
        ]
    },
    "肿瘤科": {
        "prefix": "ONCO",
        "procedures": [
            "化疗泵置入术", "经皮穿刺活检术", "热灌注治疗", "放射性粒子植入术",
            "中心静脉置管术", "胸腔穿刺引流术", "腹腔穿刺引流术",
            "鞘内注射术", "介入治疗", "射频消融术"
        ],
        "diagnoses": [
            "肺癌", "胃癌", "结直肠癌", "乳腺癌", "肝癌", "胰腺癌",
            "食管癌", "卵巢癌", "宫颈癌", "淋巴瘤", "白血病"
        ],
        "drugs": [
            "化疗药物", "靶向药物", "免疫检查点抑制剂", "抗血管生成药物",
            "激素类药物", "镇痛药物", "营养支持药物", "止吐药物"
        ]
    },
    "呼吸科": {
        "prefix": "RESP",
        "procedures": [
            "支气管镜检查", "胸腔穿刺抽液术", "经皮穿刺肺活检术",
            "睡眠监测检查", "肺功能检查", "支气管舒张试验", "FeNO检测",
            "机械通气治疗", "气管插管术", "支气管动脉栓塞术"
        ],
        "diagnoses": [
            "肺炎", "慢性阻塞性肺疾病", "支气管哮喘", "肺癌", "肺结核",
            "间质性肺疾病", "肺栓塞", "胸腔积液", "气胸", "睡眠呼吸暂停综合征"
        ],
        "drugs": [
            "支气管舒张剂", "糖皮质激素", "抗生素", "抗结核药物",
            "靶向药物", "免疫治疗药物", "祛痰药物", "氧疗设备"
        ]
    },
    "消化科": {
        "prefix": "GI",
        "procedures": [
            "胃镜检查", "结肠镜检查", "ERCP术", "经皮肝穿刺胆道引流术",
            "腹水穿刺引流术", "食管支架置入术", "胃肠道息肉切除术",
            "内镜下止血术", "胶囊内镜检查", "小肠镜检查"
        ],
        "diagnoses": [
            "胃炎", "消化性溃疡", "胃癌", "结直肠癌", "肝硬化",
            "胰腺炎", "胆囊炎", "胆管结石", "炎症性肠病", "功能性胃肠病"
        ],
        "drugs": [
            "质子泵抑制剂", "胃黏膜保护剂", "抗生素", "抗病毒药物",
            "化疗药物", "靶向药物", "利胆药物", "白蛋白"
        ]
    },
    "内分泌科": {
        "prefix": "ENDO",
        "procedures": [
            "甲状腺穿刺活检术", "胰岛素泵置入术", "动态血糖监测术",
            "肾上腺静脉采血术", "甲状腺消融术", "骨密度测定",
            "糖耐量试验", "胰岛素释放试验", "甲状腺核素扫描", "肾上腺CT检查"
        ],
        "diagnoses": [
            "糖尿病", "甲状腺功能亢进症", "甲状腺功能减退症", "甲状腺结节",
            "库欣综合征", "原发性醛固酮增多症", "嗜铬细胞瘤", "骨质疏松症",
            "高脂血症", "痛风"
        ],
        "drugs": [
            "胰岛素", "口服降糖药", "甲状腺药物", "糖皮质激素",
            "降脂药物", "降压药物", "抗痛风药物", "钙剂", "维生素D"
        ]
    },
    "肾内科": {
        "prefix": "NEPHRO",
        "procedures": [
            "血液透析", "腹膜透析", "肾穿刺活检术", "深静脉长期导管置入术",
            "动静脉内瘘形成术", "连续性肾脏替代治疗", "血浆置换术",
            "免疫吸附术", "膀胱穿刺引流术", "腹膜透析置管术"
        ],
        "diagnoses": [
            "慢性肾功能不全", "急性肾损伤", "尿毒症", "糖尿病肾病",
            "狼疮性肾炎", "IgA肾病", "多囊肾病", "肾结石", "急性肾炎", "肾病综合征"
        ],
        "drugs": [
            "透析器", "腹膜透析液", "抗排斥药物", "糖皮质激素",
            "免疫抑制剂", "降压药物", "促红细胞生成素", "铁剂", "磷结合剂"
        ]
    },
    "血液科": {
        "prefix": "HEMA",
        "procedures": [
            "骨髓穿刺术", "骨髓活检术", "腰穿鞘内注射术", "白细胞去除术",
            "红细胞去除术", "血小板去除术", "血浆置换术", "自体造血干细胞采集术",
            "异基因造血干细胞输注术", "淋巴结活检术"
        ],
        "diagnoses": [
            "急性白血病", "慢性白血病", "淋巴瘤", "多发性骨髓瘤", "骨髓增生异常综合征",
            "再生障碍性贫血", "免疫性血小板减少症", "血友病", "地中海贫血", "凝血功能障碍"
        ],
        "drugs": [
            "化疗药物", "靶向药物", "免疫治疗药物", "抗凝药物",
            "凝血因子", "免疫球蛋白", "糖皮质激素", "抗生素", "血制品"
        ]
    }
}

# 医院级别
HOSPITAL_LEVELS = ["一级", "二级", "三级", "二级及以上", "三级及以上"]

# 常见备注模板
REMARKS_TEMPLATES = [
    "需提供相关检查报告",
    "需事先申请批准",
    "限主治医师及以上人员操作",
    "需科室主任签字确认",
    "需提供知情同意书",
    "限住院患者使用",
    "门诊患者需自费",
    "每月限用{}次",
    "每日最大剂量{}",
    "需连续使用{}天以上才可报销"
]

def generate_rule_code(dept_prefix, index):
    """生成规则编码"""
    return f"{dept_prefix}-{index:03d}"

def generate_rule(dept_name, dept_info, index):
    """生成单条规则"""
    rule = {
        "code": generate_rule_code(dept_info["prefix"], index),
        "name": f"{random.choice(dept_info['procedures'])}医保支付限定",
        "department": dept_name,
        "description": _generate_description(dept_info),
        "applicable_diagnosis": random.sample(dept_info["diagnoses"], min(3, len(dept_info["diagnoses"]))),
        "applicable_procedures": [random.choice(dept_info["procedures"])],
        "restricted_hospital_level": random.choice(HOSPITAL_LEVELS),
        "restricted_drug_category": random.choice(dept_info["drugs"]) if random.random() > 0.3 else None,
        "max_days": random.choice([None, 7, 14, 21, 30]) if random.random() > 0.5 else None,
        "remarks": _generate_remarks()
    }
    return rule

def _generate_description(dept_info):
    """生成规则描述"""
    templates = [
        "{}仅限于{}患者，需提供相关检查结果。",
        "{}仅限用于{}的诊断和治疗，需科室主任审批。",
        "{}限二级以上医疗机构使用，需提前备案。",
        "{}需满足以下条件之一：{}，方可医保支付。",
        "{}限适应证患者使用，禁用于合并严重并发症者。"
    ]
    template = random.choice(templates)
    return template.format(
        random.choice(dept_info["procedures"]),
        random.choice(dept_info["diagnoses"])
    )

def _generate_remarks():
    """生成备注"""
    template = random.choice(REMARKS_TEMPLATES)
    if "{}" in template:
        return template.format(random.randint(2, 10))
    return template

def generate_all_rules():
    """生成所有规则"""
    rules = []
    rules_per_dept = 10

    for dept_name, dept_info in DEPARTMENTS.items():
        for i in range(1, rules_per_dept + 1):
            rule = generate_rule(dept_name, dept_info, i)
            rules.append(rule)

    return {"rules": rules}

def main():
    """主函数"""
    script_dir = Path(__file__).parent
    data_dir = script_dir.parent / "data"

    print("开始生成医保规则模拟数据...")

    # 生成规则
    all_rules = generate_all_rules()
    total_rules = len(all_rules["rules"])
    print(f"共生成 {total_rules} 条规则")

    # 按科室统计
    dept_count = {}
    for rule in all_rules["rules"]:
        dept = rule["department"]
        dept_count[dept] = dept_count.get(dept, 0) + 1

    print("\n各科室规则数量：")
    for dept, count in dept_count.items():
        print(f"  {dept}: {count} 条")

    # 写入文件
    data_dir.mkdir(parents=True, exist_ok=True)
    output_file = data_dir / "insurance_rules_full.yaml"

    with open(output_file, "w", encoding="utf-8") as f:
        yaml.dump(all_rules, f, allow_unicode=True, sort_keys=False, default_flow_style=False)

    print(f"\n规则已写入: {output_file}")

    # 验证文件
    with open(output_file, "r", encoding="utf-8") as f:
        loaded = yaml.safe_load(f)
        print(f"验证: 成功读取 {len(loaded['rules'])} 条规则")

if __name__ == "__main__":
    main()