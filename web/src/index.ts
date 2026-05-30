#!/usr/bin/env node

/**
 * 医保规则翻译系统 CLI (Node.js/TypeScript)
 *
 * 调用 Python FastAPI 后端进行规则搜索和翻译
 */

import { Command } from 'commander';
import chalk from 'chalk';

const API_BASE = process.env.API_BASE || 'http://localhost:8000';

interface Rule {
  code: string;
  name: string;
  description: string;
  department: string;
  restricted_hospital_level?: string;
  max_days?: number;
  restricted_drug_category?: string;
}

interface TranslationResult {
  rule_code: string;
  original_summary: string;
  operation_advice: string;
  what_if_explanation: string;
  department: string;
  language: string;
}

// 搜索规则
async function searchRules(keyword: string, department?: string): Promise<Rule[]> {
  const params = new URLSearchParams({ q: keyword });
  if (department) params.set('department', department);

  const response = await fetch(`${API_BASE}/api/rules/search?${params}`);
  if (!response.ok) {
    throw new Error(`API 错误: ${response.status}`);
  }

  const data = await response.json() as { results?: Rule[] };
  return data.results || [];
}

// 获取规则详情
async function getRule(code: string): Promise<Rule> {
  const response = await fetch(`${API_BASE}/api/rules/${code}`);
  if (!response.ok) {
    throw new Error(`规则未找到: ${code}`);
  }
  return (await response.json()) as Rule;
}

// 翻译规则
async function translateRule(code: string, language: string = 'zh'): Promise<TranslationResult> {
  const response = await fetch(`${API_BASE}/api/rules/${code}/translation?language=${language}`);
  if (!response.ok) {
    throw new Error(`翻译失败: ${response.status}`);
  }
  return (await response.json()) as TranslationResult;
}

// 批量翻译
async function batchTranslate(department: string): Promise<TranslationResult[]> {
  const response = await fetch(`${API_BASE}/api/rules/batch-translate`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ department }),
  });
  if (!response.ok) {
    throw new Error(`批量翻译失败: ${response.status}`);
  }
  return (await response.json()) as TranslationResult[];
}

// 获取科室列表
async function getDepartments(): Promise<string[]> {
  const response = await fetch(`${API_BASE}/api/departments`);
  if (!response.ok) {
    throw new Error(`获取科室失败: ${response.status}`);
  }
  const data = (await response.json()) as { departments?: string[] };
  return data.departments || [];
}

// 彩色输出搜索结果
function printSearchResults(rules: Rule[]) {
  if (rules.length === 0) {
    console.log(chalk.yellow('未找到匹配的规则'));
    return;
  }

  console.log(chalk.cyan(`\n找到 ${rules.length} 条规则:\n`));
  console.log(chalk.bold('代码'.padEnd(15)) + chalk.bold('名称'.padEnd(30)) + chalk.bold('科室'));
  console.log('-'.repeat(70));

  for (const rule of rules.slice(0, 20)) {
    console.log(
      chalk.cyan(rule.code.padEnd(15)) +
      chalk.green(rule.name.substring(0, 28).padEnd(30)) +
      chalk.magenta(rule.department)
    );
  }

  if (rules.length > 20) {
    console.log(chalk.yellow(`\n... 还有 ${rules.length - 20} 条结果未显示`));
  }
}

// 彩色输出翻译结果
function printTranslation(result: TranslationResult, ruleName: string) {
  console.log(chalk.bold.cyan(`\n规则: ${ruleName} (${result.rule_code})`));
  console.log(chalk.bold('\n【操作建议】'));
  console.log(chalk.green(result.operation_advice));
  console.log(chalk.bold('\n【如果这样做会怎样】'));
  console.log(chalk.yellow(result.what_if_explanation));
}

// 主程序
async function main() {
  const program = new Command();

  program
    .name('insurance-rule-cli')
    .description('医保规则翻译系统 CLI - 将医保规则翻译为医生能理解的操作建议')
    .version('0.1.0');

  // search 命令
  program
    .command('search')
    .description('搜索规则')
    .requiredOption('-k, --keyword <keyword>', '搜索关键词')
    .option('-d, --department <dept>', '按科室筛选')
    .action(async (options) => {
      try {
        const rules = await searchRules(options.keyword, options.department);
        printSearchResults(rules);
      } catch (error) {
        console.error(chalk.red(`错误: ${error instanceof Error ? error.message : error}`));
        process.exit(1);
      }
    });

  // translate 命令
  program
    .command('translate')
    .description('翻译指定规则')
    .requiredOption('-r, --rule-code <code>', '规则代码')
    .option('-l, --language <lang>', '目标语言 (zh/en)', 'zh')
    .action(async (options) => {
      try {
        const [rule, translation] = await Promise.all([
          getRule(options.ruleCode),
          translateRule(options.ruleCode, options.language),
        ]);
        printTranslation(translation, rule.name);
      } catch (error) {
        console.error(chalk.red(`错误: ${error instanceof Error ? error.message : error}`));
        process.exit(1);
      }
    });

  // batch-translate 命令
  program
    .command('batch')
    .description('批量翻译科室规则')
    .requiredOption('-d, --department <dept>', '科室名称')
    .action(async (options) => {
      try {
        console.log(chalk.cyan(`\n开始批量翻译科室 '${options.department}' 的规则...`));
        const results = await batchTranslate(options.department);
        console.log(chalk.green(`\n批量翻译完成！共 ${results.length} 条规则\n`));

        // 打印摘要
        console.log(chalk.bold('代码'.padEnd(15)) + chalk.bold('名称'.padEnd(30)) + chalk.bold('操作建议'));
        console.log('-'.repeat(80));

        for (const r of results.slice(0, 20)) {
          const advice = r.operation_advice.substring(0, 35) + '...';
          console.log(
            chalk.cyan(r.rule_code.padEnd(15)) +
            chalk.green(advice)
          );
        }
      } catch (error) {
        console.error(chalk.red(`错误: ${error instanceof Error ? error.message : error}`));
        process.exit(1);
      }
    });

  // list-departments 命令
  program
    .command('departments')
    .description('列出所有可用科室')
    .action(async () => {
      try {
        const depts = await getDepartments();
        console.log(chalk.bold.cyan('\n可用科室:\n'));
        for (const dept of depts) {
          console.log(chalk.green(`  • ${dept}`));
        }
      } catch (error) {
        console.error(chalk.red(`错误: ${error instanceof Error ? error.message : error}`));
        process.exit(1);
      }
    });

  // list 命令
  program
    .command('list')
    .description('列出规则')
    .option('-d, --department <dept>', '按科室筛选')
    .action(async (options) => {
      try {
        // 搜索所有规则（空关键词）
        const rules = await searchRules('', options.department);
        printSearchResults(rules);
      } catch (error) {
        console.error(chalk.red(`错误: ${error instanceof Error ? error.message : error}`));
        process.exit(1);
      }
    });

  await program.parseAsync(process.argv);
}

main().catch((error) => {
  console.error(chalk.red(`致命错误: ${error.message}`));
  process.exit(1);
});