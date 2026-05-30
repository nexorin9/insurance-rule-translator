# Medical Insurance Rule "Translator" System

Translates medical insurance audit rule text into "actionable advice that doctors can understand," with each rule accompanied by a "what happens if I do this" explanation. The rule engine validates translation accuracy, ensuring recommendations are actionable.

## Core Features

- **Rule Parsing**: Loads medical insurance rules from YAML files, supporting DRG grouping, indication restrictions, reimbursement limits, etc.
- **Intelligent Translation**: Translates rule text into doctor-understandable actionable advice with scenario explanations
- **Rule Validation**: Verifies consistency between translation results and original rule constraints
- **Multi-platform Access**: CLI tools (Python/TypeScript), Web interface, REST API

## Tech Stack

- **Python**: Rule parsing, LLM translation engine, rule validation, FastAPI service
- **TypeScript/Node.js**: CLI command-line tool
- **HTML/CSS/JS**: Web frontend (no framework dependencies)

## Directory Structure

```
insurance-rule-translator/
├── .gitignore
├── README.md
├── requirements.txt          # Python dependencies
├── package.json             # Node.js dependencies
├── buymeacoffee.png         # Donation QR code
├── src/
│   ├── rules/               # Rule parsing and indexing
│   ├── llm/                 # LLM translation engine
│   ├── validator/           # Rule validation engine
│   ├── cli/                 # Python CLI
│   └── api/                 # FastAPI service
├── web/
│   ├── package.json
│   ├── tsconfig.json
│   ├── src/
│   │   ├── index.ts         # TypeScript CLI entry point
│   │   └── commands/         # CLI commands
│   └── public/              # Web frontend page
├── data/
│   └── insurance_rules.yaml # Mock medical insurance rule data
└── scripts/
    └── generate_mock_data.py
```

## Installation

### Python Environment

```bash
pip install -r requirements.txt
```

### Node.js Environment

```bash
cd web
npm install
npm run build
```

## Startup

### Start Python API Service

```bash
python start_api.py
```

### Start Web Frontend

```bash
python start_web.py
```

### Using CLI

```bash
# Search rules
python -m src.cli.main search --keyword cardiology

# Translate rule
python -m src.cli.main translate --rule-code DRG-001

# Batch translate
python -m src.cli.main batch-translate --department cardiology
```

## Sample Rules

The system contains 30+ mock medical insurance rules covering:
- Cardiology (coronary stents, pacemakers, etc.)
- Neurology (thrombolysis for cerebral infarction, anticoagulation, etc.)
- Orthopedics (joint replacement, spinal surgery, etc.)
- General Surgery (cholecystectomy, laparoscopy, etc.)
- Oncology (chemotherapy, radiotherapy, etc.)

## Feature Examples

### Rule Search Interface
Rule search supports keyword retrieval and department filtering for quick rule positioning.

### Rule Details and Translation
Click a rule to view the detail page, including:
- Original rule text (medical insurance policy text)
- Translation result (actionable advice doctors can understand)
- "What happens if I do this" scenario explanation
- Validation status (whether translation complies with original rule constraints)

### Batch Translation
Supports batch translation by department, with CSV export for reporting and archiving.

## Screenshots

| Interface | Description |
|------|------|
| Rule Search Page | Supports keyword + department dual filtering |
| Rule Detail Page | Shows original text, translation, actionable advice, validation status |
| Batch Translation Page | Progress bar + result list + CSV export |

## API Endpoints

- `GET /api/rules/search?q=<keyword>` - Search rules
- `GET /api/rules/{code}` - Get rule details
- `GET /api/rules/{code}/translation` - Get translation result
- `GET /api/departments` - Get department list
- `POST /api/rules/batch-translate` - Batch translate

## Notes

- Currently in Mock mode; translation results are preset values
- Real API key can be configured via environment variables (OPENAI_API_KEY / ANTHROPIC_API_KEY)
- Cache file stored in `data/translation_cache.json`