# Agent 2 — Automation Code Generator

Agent 2 will generate automation code from test cases approved by Agent 1. It will consume Agent 1's approved test-case output and keep its generated artifacts separate.

No implementation is included yet.

## Structure

```text
agent_2_automation_generator/
├── README.md
├── config/       # Agent 2 configuration
├── graph/        # Workflow and state
├── nodes/        # Workflow steps
├── prompts/      # Generation prompts
├── schemas/      # Input and output contracts
├── tests/        # Agent 2 tests
└── output/       # Generated automation artifacts
```
