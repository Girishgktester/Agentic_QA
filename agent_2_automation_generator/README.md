# Agent 2 — Automation Code Generator

Agent 2 will generate automation code from test cases approved by Agent 1. It will consume Agent 1's approved test-case output and keep its generated artifacts separate.

No implementation is included yet.

## Structure

```text
agent_2_automation_generator/
├── README.md
├── requirements.txt
├── .env
├── config/
│   ├── settings.py
│   └── llm_config.py
├── graph/
│   ├── state.py
│   ├── workflow.py
│   └── routing.py
├── nodes/
│   ├── input_loader.py
│   ├── test_case_analyzer.py
│   ├── code_generator.py
│   ├── code_validator.py
│   ├── automation_executor.py
│   ├── result_analyzer.py
│   └── human_review.py
├── prompts/
│   ├── automation_generation.txt
│   └── result_analysis.txt
├── schemas/
│   ├── automation.py
│   └── execution.py
├── tests/
│   ├── test_input_loader.py
│   ├── test_code_generator.py
│   ├── test_code_validator.py
│   └── test_executor.py
└── output/
    ├── generated_tests/
    └── execution_reports/
```

All implementation and prompt files are placeholders. Keep local credentials in `.env`; do not commit it.
