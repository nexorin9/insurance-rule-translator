"""Python CLI 主入口 - 医保规则翻译系统命令行工具"""
import argparse
import sys
from typing import Optional

from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.text import Text

from insurance_translator.rules.rule_parser import RuleParser, Rule
from insurance_translator.rules.rule_index import RuleIndex
from insurance_translator.llm.translator import MockTranslator, create_translator
from insurance_translator.validator.rule_validator import RuleValidator
from insurance_translator.validator.translation_cache import TranslationCache


console = Console()


def load_rules_data():
    """加载规则数据"""
    try:
        rules = RuleParser.load_rules('data/insurance_rules.yaml')
        index = RuleIndex()
        index.index_rules(rules)
        return rules, index
    except FileNotFoundError:
        console.print("[yellow]警告：未找到 insurance_rules.yaml，使用空数据[/yellow]")
        return [], RuleIndex()


def cmd_search(args):
    """搜索规则命令"""
    rules, index = load_rules_data()

    if not args.keyword:
        console.print("[red]错误：请提供搜索关键词[/red]")
        return 1

    results = index.search(args.keyword)

    # 可选：按科室过滤
    if args.department:
        results = [r for r in results if r.department == args.department]

    if not results:
        console.print(f"[yellow]未找到包含 '{args.keyword}' 的规则[/yellow]")
        return 0

    # 显示结果
    table = Table(title=f"搜索结果: '{args.keyword}' (共 {len(results)} 条)")
    table.add_column("代码", style="cyan")
    table.add_column("名称", style="green")
    table.add_column("科室", style="magenta")
    table.add_column("描述", style="white")

    for rule in results[:20]:  # 最多显示20条
        desc = rule.description[:50] + "..." if len(rule.description) > 50 else rule.description
        table.add_row(rule.code, rule.name, rule.department, desc)

    console.print(table)

    if len(results) > 20:
        console.print(f"[yellow]... 还有 {len(results) - 20} 条结果未显示[/yellow]")

    return 0


def cmd_list(args):
    """列出规则命令"""
    rules, index = load_rules_data()

    if args.department:
        results = RuleParser.filter_by_department(rules, args.department)
        title = f"科室 '{args.department}' 的规则 (共 {len(results)} 条)"
    else:
        results = rules
        title = f"所有规则 (共 {len(results)} 条)"

    if not results:
        console.print("[yellow]没有找到规则[/yellow]")
        return 0

    table = Table(title=title)
    table.add_column("代码", style="cyan")
    table.add_column("名称", style="green")
    table.add_column("科室", style="magenta")

    for rule in results[:50]:
        table.add_row(rule.code, rule.name, rule.department)

    console.print(table)

    if len(results) > 50:
        console.print(f"[yellow]... 还有 {len(results) - 50} 条结果未显示[/yellow]")

    return 0


def cmd_translate(args):
    """翻译规则命令"""
    rules, index = load_rules_data()

    # 查找规则
    rule = RuleParser.get_rule_by_code(rules, args.rule_code)
    if not rule:
        console.print(f"[red]错误：未找到规则 '{args.rule_code}'[/red]")
        return 1

    # 检查缓存
    cache = TranslationCache()
    language = args.language or "zh"
    cached = cache.get(args.rule_code, language)

    if cached and not args.no_cache:
        console.print(Panel(
            "[green]从缓存加载翻译结果[/green]",
            title="缓存命中"
        ))
        translation_data = cached
    else:
        # 执行翻译
        translator = create_translator(args.provider or "mock")
        context = {"language": language}

        translation_obj = translator.translate_rule(rule, context)
        translation_data = translation_obj.to_dict()

        # 写入缓存
        cache.set(args.rule_code, language, translation_data)

    # 显示翻译结果
    console.print(Panel(
        f"[bold cyan]{rule.name}[/bold cyan] ({rule.code})",
        title="规则信息"
    ))

    console.print(Panel(
        translation_data.get('operation_advice', ''),
        title="操作建议",
        border_style="green"
    ))

    console.print(Panel(
        translation_data.get('what_if_explanation', ''),
        title="如果这样做会怎样",
        border_style="yellow"
    ))

    # 执行校验
    if args.validate:
        validator = RuleValidator()
        from insurance_translator.llm.translator import TranslationResult
        translation_obj = TranslationResult(
            rule_code=translation_data['rule_code'],
            original_summary=translation_data.get('original_summary', ''),
            operation_advice=translation_data.get('operation_advice', ''),
            what_if_explanation=translation_data.get('what_if_explanation', ''),
            department=translation_data.get('department', '')
        )
        validation_result = validator.validate_translation(rule, translation_obj)

        if validation_result.is_valid:
            console.print("[green]✓ 校验通过[/green]")
        else:
            console.print(f"[red]✗ 校验失败，发现 {len(validation_result.violations)} 个问题[/red]")
            for v in validation_result.violations:
                console.print(f"  - [{v.severity.value}] {v.message}")

    return 0


def cmd_batch_translate(args):
    """批量翻译命令"""
    rules, index = load_rules_data()

    # 获取科室规则
    if args.department:
        dept_rules = RuleParser.filter_by_department(rules, args.department)
        if not dept_rules:
            console.print(f"[red]错误：未找到科室 '{args.department}' 的规则[/red]")
            return 1
    else:
        console.print("[red]错误：请指定科室 (--department)[/red]")
        return 1

    console.print(f"[cyan]开始批量翻译科室 '{args.department}' 的 {len(dept_rules)} 条规则...[/cyan]")

    translator = create_translator(args.provider or "mock")
    cache = TranslationCache()
    results = []

    for i, rule in enumerate(dept_rules):
        # 检查缓存
        cached = cache.get(rule.code, args.language or "zh")
        if cached and not args.no_cache:
            translation_data = cached
        else:
            translation_obj = translator.translate_rule(rule, {"language": args.language or "zh"})
            translation_data = translation_obj.to_dict()
            cache.set(rule.code, args.language or "zh", translation_data)

        results.append({
            'rule': rule,
            'translation': translation_data
        })

        # 进度显示
        console.print(f"\r处理进度: {i + 1}/{len(dept_rules)}", end="")

    console.print()  # 换行

    # 输出结果
    if args.output:
        import json
        output_data = [
            {
                'code': r['rule'].code,
                'name': r['rule'].name,
                'department': r['rule'].department,
                'translation': r['translation']
            }
            for r in results
        ]
        with open(args.output, 'w', encoding='utf-8') as f:
            json.dump(output_data, f, ensure_ascii=False, indent=2)
        console.print(f"[green]结果已保存到 {args.output}[/green]")
    else:
        # 显示摘要
        table = Table(title=f"科室 '{args.department}' 批量翻译结果")
        table.add_column("代码", style="cyan")
        table.add_column("名称", style="green")
        table.add_column("操作建议摘要", style="white")

        for r in results:
            advice = r['translation'].get('operation_advice', '')[:60]
            table.add_row(r['rule'].code, r['rule'].name, advice)

        console.print(table)

    console.print(f"[green]批量翻译完成！共处理 {len(results)} 条规则[/green]")
    return 0


def cmd_departments(args):
    """列出所有科室"""
    rules, index = load_rules_data()
    departments = RuleParser.get_departments(rules)

    if not departments:
        console.print("[yellow]未找到任何科室[/yellow]")
        return 0

    console.print("[bold cyan]可用科室列表：[/bold cyan]")
    for dept in departments:
        count = len(RuleParser.filter_by_department(rules, dept))
        console.print(f"  • {dept} ({count} 条规则)")

    return 0


def main():
    """主入口"""
    parser = argparse.ArgumentParser(
        description="医保规则翻译系统 CLI",
        formatter_class=argparse.RawDescriptionHelpFormatter
    )

    subparsers = parser.add_subparsers(dest="command", help="可用命令")

    # search 命令
    search_parser = subparsers.add_parser("search", help="搜索规则")
    search_parser.add_argument("--keyword", "-k", required=True, help="搜索关键词")
    search_parser.add_argument("--department", "-d", help="按科室筛选")
    search_parser.set_defaults(func=cmd_search)

    # list 命令
    list_parser = subparsers.add_parser("list", help="列出规则")
    list_parser.add_argument("--department", "-d", help="按科室筛选")
    list_parser.set_defaults(func=cmd_list)

    # translate 命令
    translate_parser = subparsers.add_parser("translate", help="翻译规则")
    translate_parser.add_argument("--rule-code", "-r", required=True, help="规则代码")
    translate_parser.add_argument("--language", "-l", default="zh", help="目标语言 (zh/en)")
    translate_parser.add_argument("--provider", "-p", help="翻译器类型 (mock/openai/anthropic)")
    translate_parser.add_argument("--validate", action="store_true", help="执行校验")
    translate_parser.add_argument("--no-cache", action="store_true", help="跳过缓存")
    translate_parser.set_defaults(func=cmd_translate)

    # batch-translate 命令
    batch_parser = subparsers.add_parser("batch-translate", help="批量翻译")
    batch_parser.add_argument("--department", "-d", required=True, help="科室名称")
    batch_parser.add_argument("--language", "-l", default="zh", help="目标语言")
    batch_parser.add_argument("--provider", "-p", help="翻译器类型")
    batch_parser.add_argument("--output", "-o", help="输出文件路径 (JSON)")
    batch_parser.add_argument("--no-cache", action="store_true", help="跳过缓存")
    batch_parser.set_defaults(func=cmd_batch_translate)

    # departments 命令
    dept_parser = subparsers.add_parser("departments", help="列出所有科室")
    dept_parser.set_defaults(func=cmd_departments)

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        return 0

    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())