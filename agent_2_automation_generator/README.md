# Agent 2 — Automation Code Generator

Agent 2 generates Playwright automation code from test cases approved by Agent 1. It consumes Agent 1's approved test-case output and generates executable TypeScript Playwright tests with iterative fixing capabilities.

## Features

- **Test Case Loading**: Loads approved test cases from Agent 1 output
- **Page Analysis**: Uses Playwright to capture real page snapshots (ARIA snapshots)
- **Code Generation**: AI-powered Playwright test generation in TypeScript
- **DeepEval Validation**: Informational Answer Relevancy, Faithfulness, Hallucination, and custom Automation Quality evaluations for generated code
- **Test Execution**: Runs generated tests with Playwright Test runner
- **Iterative Fixing**: Automatically fixes failing tests up to 3 attempts using error context
- **Human Review**: Optional human-in-the-loop for generated automation
- **State Management**: LangGraph-based workflow with checkpointing

## Structure

```
agent_2_automation_generator/
├── README.md
├── requirements.txt
├── .env / .env.example
├── pytest.ini
├── config/
│   ├── settings.py            # LLM config, model settings
│   └── llm_config.py
├── graph/
│   ├── state.py               # Agent2State TypedDict
│   ├── workflow.py            # Graph builder (empty, to be implemented)
│   ├── builder.py             # Main graph builder
│   ├── routing.py             # Routing logic for test results
│   └── __init__.py
├── nodes/
│   ├── input_loader.py        # Load test cases from JSON
│   ├── page_reader.py         # Capture page snapshot via Playwright
│   ├── code_generator.py      # Generate Playwright tests
│   ├── code_validator.py      # Validate generated code syntax
│   ├── code_saver.py          # Save tests to filesystem
│   ├── human_review.py        # Human interrupt for review
│   ├── automation_executor.py # Execute Playwright tests
│   ├── result_analyzer.py     # Analyze test results
│   ├── code_fixer.py          # Fix failing tests
│   └── __init__.py
├── schemas/
│   ├── test_case.py           # TestCase / TestCases (shared with Agent 1)
│   ├── automation.py          # Automation-specific schemas
│   ├── execution.py           # Execution result schemas
│   └── __init__.py
├── prompts/
│   ├── automation_generation.txt
│   └── code_fixing.txt
├── tests/
│   ├── routing_test.py
│   ├── test_automation_executor.py
│   ├── test_code_fixer.py
│   ├── test_code_generator.py
│   ├── test_code_saver.py
│   ├── test_code_validator.py
│   ├── test_executor.py
│   ├── test_input_loader.py
│   └── test_page_reader.py
└── output/
    ├── generated_tests/
    └── execution_reports/
```

## Quick Start

### Prerequisites

- Python 3.11+
- Node.js 18+ (for Playwright)
- OpenAI API key (or compatible LLM provider)

### Installation

```bash
cd agent_2_automation_generator
pip install -r requirements.txt
playwright install chromium
```

### Configuration

1. Copy `.env.example` to `.env`:
   ```bash
   cp .env.example .env
   ```

2. Add your API keys to `.env`:
   ```env
   OPENAI_API_KEY=your-key-here
   ```

3. Ensure Agent 1 has generated test cases at the expected input path

### Running the Agent

The main entry point is under development. Currently you can:

1. **Run tests** to verify functionality:
   ```bash
   python -m pytest
   ```

2. **Build and inspect the graph**:
   ```bash
   python -c "from graph.builder import build_graph; g = build_graph(); print(g.get_graph().draw_ascii())"
   ```

3. **Run individual nodes** for testing:
   ```python
   from nodes.input_loader import load_test_cases
   from nodes.page_reader import read_page
   # etc.
   ```

### Running Tests

```bash
# From project directory
python -m pytest

# Or from repository root
python -m pytest agent_2_automation_generator/tests

# Run specific test file
python -m pytest tests/routing_test.py -v
```

### Test Results

The Agent 2 test suite currently passes all 17 tests.

## Workflow

```
START
  │
  ▼
load_test_cases ──► read_page ──► generate_automated_tests ──► save_test_automated_tests ──► run_test
                                                                                              │
                                                ┌─────────────────────────────────────────────┘
                                                ▼
                                    ┌─────────────────────┐
                                    │ route_test_result   │
                                    └─────────┬───────────┘
                                              │
                              ┌───────────────┴───────────────┐
                              ▼                               ▼
                         fix_test                          FINISHED
                              │
                              ▼
                      save_test_automated_tests
                              │
                              ▼
                         run_test (retry)
```

## Key Components

### State (`graph/state.py`)
`Agent2State` TypedDict with fields for:
- Input: `input_file`, `app_url`, `playwright_project_path`
- Test cases: `test_cases` (list of TestCase from Agent 1)
- Page analysis: `page_snapshot` (ARIA snapshot from Playwright)
- Code generation: `test_code`, `generated_test_path`, `automated_output_file`
- Execution: `run_result`, `passed`
- Retry: `automation_attempts`, `decision`, `feedback`
- Workflow: `status`, `error`

### Routing (`graph/routing.py`)
`route_test_result(state) -> Literal["finished", "fix"]`:
- Returns `"finished"` if test passed OR attempts >= 3
- Returns `"fix"` if test failed AND attempts < 3

### Graph Builder (`graph/builder.py`)
Compiles the full LangGraph workflow with:
- Sequential nodes for loading, reading, generating, saving, executing
- Conditional edge from `run_test` to either `fix_test` or `END`
- Retry loop from `fix_test` back to `save_test_automated_tests`

## Test Case Format (Shared with Agent 1)

Input test cases follow the `TestCases` schema:
```json
{
  "test_cases": [
    {
      "test_case_id": "TC-LOGIN-001",
      "title": "Enter a username on the login page",
      "test_data": {"URL": "...", "Username": "Admin"},
      "steps": ["Open the login URL.", "Enter Admin in the Username field."],
      "expected_result": "The username is entered in the Username field.",
      "actual_result": "",
      "covered_criteria": ["AC1"]
    }
  ]
}
```

## DeepEval Validation

After generating the TypeScript, Agent 2 evaluates it against the manual test case and page snapshot using the configured `LLM_MODEL` (default: `gpt-6-luna`):

- **Answer Relevancy** checks whether the code matches the manual test's purpose.
- **Faithfulness** checks whether the generated actions and locators are grounded in the supplied test case and page snapshot.
- **Hallucination** flags actions, controls, or behavior unsupported by those inputs.
- **Automation Quality (G-Eval)** assesses intent and step coverage, snapshot-grounded locators, and assertions for the expected result.

Each metric reports its score, reason, and pass status with a `0.7` threshold. These evaluations are informational only: metric failures or DeepEval errors do not block saving or executing the generated test. Playwright execution remains the runtime success check.

## Generated Output

Playwright TypeScript tests saved to `output/generated_tests/`:
```typescript
import { test, expect } from '@playwright/test';

test('Verify login page', async ({ page }) => {
    await page.goto('https://example.com');
    await expect(page.getByRole('textbox', { name: 'Username' })).toBeVisible();
    // ... more steps
});
```

## Environment Variables

| Variable | Description | Required |
|----------|-------------|----------|
| `OPENAI_API_KEY` | OpenAI API key | Yes |
| `LLM_MODEL` | LLM and DeepEval model (default: gpt-6-luna) | No |

## Recent Fixes (December 2026)

- Fixed all relative import issues across the project
- Standardized imports to use absolute paths from project root (`graph.*`, `nodes.*`, `schemas.*`, `config.*`)
- Fixed pytest configuration (`pythonpath = ..`) compatibility
- All **17 tests** now pass consistently
- Graph builds and visualizes correctly
- DeepEval validation integrated (Answer Relevancy, Faithfulness, Hallucination, Automation Quality)

## License

Internal use only.