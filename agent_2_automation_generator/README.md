# Agent 2 — Automation Code Generator

Agent 2 will generate automation code from test cases approved by Agent 1. It will consume Agent 1's approved test-case output and keep its generated artifacts separate.

The input loader and test-case schema are implemented; the other Python and prompt files are placeholders.

Implemented nodes use the shared `Agent2State` contract from `graph/state.py` for state fields and types.

## Structure

```text
agent_2_automation_generator/
├── README.md
├── requirements.txt
├── .env
├── pytest.ini
├── config/
│   ├── settings.py
│   └── llm_config.py
├── graph/
│   ├── state.py
│   ├── workflow.py
│   └── routing.py
├── nodes/
│   ├── input_loader.py
│   ├── page_reader.py
│   ├── code_generator.py
│   ├── code_validator.py
│   ├── code_saver.py
│   ├── human_review.py
│   ├── automation_executor.py
│   ├── result_analyzer.py
│   └── code_fixer.py
├── prompts/
│   ├── automation_generation.txt
│   └── code_fixing.txt
├── schemas/
│   ├── test_case.py
│   ├── automation.py
│   └── execution.py
├── utils/
│   └── code_cleaner.py
├── tests/
│   ├── test_input_loader.py
│   ├── test_page_reader.py
│   ├── test_code_generator.py
│   ├── test_code_validator.py
│   ├── test_code_saver.py
│   ├── test_code_fixer.py
│   ├── test_automation_executor.py
│   └── test_executor.py
└── output/
    ├── generated_tests/
    └── execution_reports/
```

The remaining Python and prompt files are placeholders. Keep local credentials in `.env`; do not commit it.

Run the Agent 2 tests from the repository root with:

```powershell
python -m pytest agent_2_automation_generator/tests
```

Or, from this directory, run:

```powershell
python -m pytest
```
