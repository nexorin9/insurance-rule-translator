# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.1.0] - 2026-05-30

### Added

- **医保规则「翻译官」系统** - 将医保审核规则翻译为医生可理解的操作建议

#### 核心功能
- 规则解析引擎：从 YAML 文件加载医保规则，支持 DRG 分组、适应证限制、报销限制等
- 智能翻译引擎：Mock 模式，支持多语言（中文/English）
- 规则校验引擎：验证翻译结果与原规则约束的一致性
- 翻译结果缓存：避免重复调用 LLM

#### CLI 工具
- Python CLI：`python -m src.cli.main` 或 `python -m insurance_translator.cli.main`
  - `search --keyword`：搜索规则
  - `translate --rule-code`：翻译单条规则
  - `batch-translate --department`：批量翻译科室规则
- TypeScript/Node.js CLI（位于 web/ 目录）
  - `./cli search`：搜索规则
  - `./cli translate`：翻译规则
  - `./cli batch`：批量翻译

#### Web 界面
- `index.html` - 规则搜索首页，支持分类树和关键词搜索
- `rule.html` - 规则详情页，显示原文、翻译、操作建议
- `department.html` - 科室规则浏览页面
- `batch.html` - 批量翻译进度页面
- `favorites.html` - 收藏规则页面
- `history.html` - 浏览历史页面
- 中英文切换支持（index_en.html, rule_en.html）

#### API 服务
- `GET /api/health` - 健康检查
- `GET /api/departments` - 获取科室列表
- `GET /api/rules/search?q=` - 搜索规则
- `GET /api/rules/{code}` - 获取规则详情
- `GET /api/rules/{code}/translation` - 获取翻译结果
- `POST /api/rules/batch-translate` - 批量翻译
- `POST /api/feedback` - 提交翻译质量评分

#### 技术栈
- Python + FastAPI（API 服务）
- Python（规则解析、LLM 翻译、规则校验）
- TypeScript/Node.js（CLI 工具）
- 原生 HTML/CSS/JS（Web 前端，无框架依赖）

#### 示例数据
- `data/insurance_rules.yaml` - 30+ 条规则，覆盖 5 个科室
- `data/insurance_rules_full.yaml` - 100 条规则，覆盖 10 个科室

### Technical Notes

- 当前为 Mock 模式，翻译结果为预设值
- 真实 API key 可在环境变量中配置（OPENAI_API_KEY / ANTHROPIC_API_KEY）
- 缓存文件存储在 `data/translation_cache.json`