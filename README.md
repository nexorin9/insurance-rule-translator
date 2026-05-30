# 医保规则「翻译官」系统

将医保审核规则文本翻译为「医生能看懂的操作建议」，每条规则附带「如果这样做会怎样」的说明。规则引擎校验翻译准确性，确保建议可操作。

## 核心功能

- **规则解析**：从 YAML 文件加载医保规则，支持 DRG 分组、适应证限制、报销限制等
- **智能翻译**：将规则文本翻译为医生可理解的操作建议，附带情景说明
- **规则校验**：验证翻译结果与原规则约束的一致性
- **多端访问**：CLI 工具（Python/TypeScript）、Web 界面、REST API

## 技术栈

- **Python**：规则解析、LLM 翻译引擎、规则校验、FastAPI 服务
- **TypeScript/Node.js**：CLI 命令行工具
- **HTML/CSS/JS**：Web 前端（无框架依赖）

## 目录结构

```
insurance-rule-translator/
├── .gitignore
├── README.md
├── requirements.txt          # Python 依赖
├── package.json             # Node.js 依赖
├── buymeacoffee.png         # 打赏二维码
├── src/
│   ├── rules/               # 规则解析和索引
│   ├── llm/                 # LLM 翻译引擎
│   ├── validator/           # 规则校验引擎
│   ├── cli/                 # Python CLI
│   └── api/                 # FastAPI 服务
├── web/
│   ├── package.json
│   ├── tsconfig.json
│   ├── src/
│   │   ├── index.ts         # TypeScript CLI 入口
│   │   └── commands/         # CLI 命令
│   └── public/              # Web 前端页面
├── data/
│   └── insurance_rules.yaml # 模拟医保规则数据
└── scripts/
    └── generate_mock_data.py
```

## 安装

### Python 环境

```bash
pip install -r requirements.txt
```

### Node.js 环境

```bash
cd web
npm install
npm run build
```

## 启动

### 启动 Python API 服务

```bash
python start_api.py
```

### 启动 Web 前端

```bash
python start_web.py
```

### 使用 CLI

```bash
# 搜索规则
python -m src.cli.main search --keyword 心内科

# 翻译规则
python -m src.cli.main translate --rule-code DRG-001

# 批量翻译
python -m src.cli.main batch-translate --department 心内科
```

## 示例规则

系统包含 30+ 条模拟医保规则，覆盖：
- 心内科（冠脉支架、起搏器等）
- 神经内科（脑梗死溶栓、抗凝等）
- 骨科（关节置换、脊柱手术等）
- 普外科（胆囊切除、腹腔镜等）
- 肿瘤科（化疗、放疗等）

## 功能示例

### 规则搜索界面
规则搜索支持关键词检索和科室筛选，可快速定位目标规则。

### 规则详情与翻译
点击规则可查看详情页，包括：
- 规则原文（医保政策文本）
- 翻译结果（医生可理解的操作建议）
- 「如果这样做会怎样」的情景说明
- 校验状态（验证翻译是否符合原规则约束）

### 批量翻译
支持按科室批量翻译规则，可导出 CSV 便于汇报和存档。

## 示例截图

| 界面 | 说明 |
|------|------|
| 规则搜索页 | 支持关键词 + 科室双重过滤 |
| 规则详情页 | 显示原文、翻译、操作建议、校验状态 |
| 批量翻译页 | 进度条 + 结果列表 + CSV 导出 |

## API 端点

- `GET /api/rules/search?q=<keyword>` - 搜索规则
- `GET /api/rules/{code}` - 获取规则详情
- `GET /api/rules/{code}/translation` - 获取翻译结果
- `GET /api/departments` - 获取科室列表
- `POST /api/rules/batch-translate` - 批量翻译

## 注意事项

- 当前为 Mock 模式，翻译结果为预设值
- 真实 API key 可在环境变量中配置（OPENAI_API_KEY / ANTHROPIC_API_KEY）
- 缓存文件存储在 `data/translation_cache.json`

---

## 支持作者

如果您觉得这个项目对您有帮助，欢迎打赏支持！
Wechat:gdgdmp
![Buy Me a Coffee](buymeacoffee.png)

**Buy me a coffee (crypto)**

| 币种 | 地址 |
|------|------|
| BTC | `bc1qc0f5tv577z7yt59tw8sqaq3tey98xehy32frzd` |
| ETH / USDT | `0x3b7b6c47491e4778157f0756102f134d05070704` |
| SOL | `6Xuk373zc6x6XWcAAuqvbWW92zabJdCmN3CSwpsVM6sd` |