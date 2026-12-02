# Agent 1 — Test Case Generator

Agent 1 generates manual test cases from requirement documents using a LangGraph-based workflow. It analyzes requirements, generates test cases, validates them with DeepEval metrics, ensures traceability to acceptance criteria, and supports human-in-the-loop review.

## Features

- **Document Analysis**: Loads and analyzes requirement documents
- **Test Case Generation**: AI-powered test case generation with structured output
- **Quality Evaluation**: Uses DeepEval metrics (Answer Relevancy, Faithfulness, GEval) for quality assessment
- **Traceability Tracking**: Maps test cases to acceptance criteria
- **Human-in-the-Loop**: Interactive review with approve/edit/reject workflow
- **Checkpointing**: LangGraph memory saver for workflow state persistence

## Structure

```
agent_1_testcase_generator/
├── README.md
├── requirements.txt
├── .env / .env.example
├── pytest.ini
├── main.py                    # Entry point
├── config/
│   ├── settings.py            # LLM config, model settings, constants
│   └── __init__.py
├── graph/
│   ├── state.py               # TestState TypedDict
│   ├── workflow.py            # Graph builder
│   ├── decisions.py           # Routing logic
│   └── __init__.py
├── nodes/
│   ├── document.py            # Load requirement document
│   ├── analysis.py            # Analyze requirements
│   ├── generation.py          # Generate test cases
│   ├── evaluation.py          # DeepEval quality metrics
│   ├── traceability.py        # Acceptance criteria traceability
│   ├── human_review.py        # Human interrupt node
│   ├── save.py                # Save approved test cases
│   └── __init__.py
├── schemas/
│   ├── test_case.py           # TestCase / TestCases Pydantic models
│   └── __init__.py
├── prompts/
│   └── (prompt templates)
├── tests/
│   ├── test_workflow.py
│   ├── test_workflow_decisions.py
│   ├── test_generation.py
│   ├── test_evaluation.py
│   ├── test_traceability.py
│   ├── test_analysis.py
│   ├── test_nodes.py
│   ├── test_save.py
│   ├── test_human_review.py
│   ├── test_decisions.py
│   ├── test_schema.py
│   └── test_golden_quality.py
├── testcases/
│   └── TC001.txt              # Sample requirement document
└── output/
    └── (generated test cases)
```

## Quick Start

### Prerequisites

- Python 3.11+
- OpenAI API key (or compatible LLM provider)

### Installation

```bash
cd agent_1_testcase_generator
pip install -r requirements.txt
playwright install  # If using browser automation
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

### Running the Agent

From the project directory:

```bash
python main.py
```

The workflow will:
1. Load the requirement document from `testcases/TC001.txt`
2. Analyze requirements
3. Generate test cases
4. Validate quality with DeepEval
5. Check traceability to acceptance criteria
6. Pause for human review (approve/edit/reject)
7. Save approved test cases to `output/test_cases.json`

### Running Tests

```bash
# From project directory
python -m pytest

# Or from repository root
python -m pytest agent_1_testcase_generator/tests
```

### Test Output

All **55 tests** pass, covering:
- Graph compilation and routing
- Node functionality (document, analysis, generation, evaluation, traceability, save, human review)
- Schema validation
- Decision routing logic
- Workflow integration tests
- Golden quality test cases

## Workflow Diagram

```
START
  │
  ▼
load_document ──► analyze_requirements ──► generate_test_cases ──► trace_test_cases
                                                                  │
                                              ┌───────────────────┴───────────────────┐
                                              ▼                                       ▼
                                    validate_test_cases ◄────────────── generate_test_cases
                                              │
                                              ▼
                                        human_review ◄────────────── generate_test_cases
                                              │
                              ┌───────────────┼───────────────┐
                              ▼               ▼               ▼
                          save_test_cases   END           generate_test_cases
                              │
                              ▼
                             END
```

## Key Components

### State (`graph/state.py`)
`TestState` TypedDict with fields for:
- Input: `input_file`, `user_story`, `output_file`
- Processing: `analysis`, `test_cases`, `attempts`, `feedback`, `decision`
- Evaluation: `relevancy_score`, `faithfulness_score`, `quality_score`, etc.
- Traceability: `acceptance_criteria`, `criterion_coverage`, `traceability_pass`
- Workflow: `traceability_reason`, `quality_reason`, `relevancy_reason`

### Routing (`graph/decisions.py`)
Three routing functions:
- `route_after_traceability`: Routes to validation or regeneration
- `route_after_evaluation`: Routes to human review or regeneration
- `route` (alias for `route_after_review`): Handles approve/edit/reject

### Nodes
Each node is a pure function `State -> Partial[State]` for testability and composability.

## Output Format

Generated test cases follow the `TestCases` schema:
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

## Environment Variables

| Variable | Description | Required |
|----------|-------------|----------|
| `OPENAI_API_KEY` | OpenAI API key | Yes |
| `MODEL_NAME` | LLM model (default: gpt-4o-mini) | No |
| `MAX_ATTEMPTS` | Max regeneration attempts (default: 3) | No |

## Recent Updates (December 2026)

- Fixed all relative import issues across the project
- Standardized imports to use absolute paths from project root (`graph.*`, `nodes.*`, `schemas.*`, `config.*`)
- All **55 tests** pass consistently
- Graph builds and visualizes correctly
- Golden quality test cases added for regression tracking
- DeepEval integration stabilized (Answer Relevancy, Faithfulness, GEval)

## License

Internal use only.