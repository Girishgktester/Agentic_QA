"# Agentic QA

Agentic QA is a Python-based, human-in-the-loop test-case generation workflow. It uses LangGraph to coordinate document loading, requirement analysis, structured test-case generation, automated evaluation, reviewer feedback, and approval-based persistence.

The current example processes a login user story for OrangeHRM and can produce approved test cases in JSON format.

## Features

- Loads user stories and requirement documents from text files.
- Uses an OpenAI-compatible chat model to analyze requirements.
- Generates schema-validated manual test cases with Pydantic.
- Checks generated test cases against numbered acceptance criteria.
- Evaluates generated output with DeepEval answer-relevancy, faithfulness, and test-case quality metrics.
- Regenerates test cases when coverage or the quality gate fails, up to the configured attempt limit.
- Pauses for human review using LangGraph interrupts.
- Supports three review decisions:
  - `approve`: save the generated test case.
  - `edit`: provide feedback and regenerate the test case.
  - `reject`: end the workflow without saving an approved result.
- Uses LangGraph `MemorySaver` checkpointing to resume the interrupted workflow.

## Workflow

The workflow is defined in `agent_1_testcase_generator/graph/workflow.py`:

```text
START
  |
  v
load_document
  |
  v
analyze_requirements
  |
  v
generate_test_cases
  |
  v
trace_test_cases
  |--------- uncovered criteria --> generate_test_cases
  |--------- all criteria covered
  v
validate_test_cases
  |--------- quality failure -----> generate_test_cases
  |--------- quality passes
  |
  v
human_review
  |--------- approve --------> save_test_cases --> END
  |--------- edit -----------> generate_test_cases
  |--------- reject ---------> END
```

### Workflow stages

1. **Load document**
   - Reads the file specified by `input_file` as UTF-8 text.
   - Stores the contents in the workflow state as `user_story`.

2. **Analyze requirements**
   - Sends the user story to the configured LLM.
   - Extracts the user goal, expected behavior, acceptance criteria, and edge cases.
   - Instructs the model not to invent requirements.

3. **Generate test cases**
   - Uses structured output with the `TestCases` Pydantic schema.
   - Instructs the model to generate one or more test cases covering every acceptance criterion.
   - Leaves `actual_result` blank for execution-time completion.
   - Uses traceability, quality-evaluation, or reviewer feedback when regenerating.

4. **Check acceptance-criterion coverage**
   - Extracts numbered acceptance criteria such as `AC1` and `AC2`.
   - Maps each criterion to the test cases that declare it in `covered_criteria`.
   - Regenerates test cases when criteria are uncovered or unknown criterion IDs are used. If the attempt limit is reached, the workflow ends without approval.

5. **Evaluate test cases**
   - Builds a DeepEval `LLMTestCase` using the original story, generated output, and requirement analysis.
   - Calculates answer relevancy and faithfulness scores and reasons, plus a GEval test-case quality score.
   - Uses a threshold of `0.7` for all three metrics. The quality metric gates progression to human review; a failed quality check triggers regeneration until the attempt limit is reached.
   - Stores scores, reasons, and pass/fail flags in the graph state.

6. **Human review**
   - Interrupts execution and waits for a decision.
   - The CLI accepts `approve`, `edit`, or `reject`.

7. **Save approved output**
   - Validates that the generated value is valid JSON.
   - Creates the output directory if necessary.
   - Writes the approved JSON to the configured output path.

## Repository structure

```text
.
├── agent_1_testcase_generator/
│   ├── AGENT_1_STATUS.md         # Agent 1 implementation status
│   ├── IMPROVEMENTS.md           # Agent 1 improvement roadmap
│   ├── config/
│   │   └── settings.py          # Environment loading and LLM configuration
│   ├── graph/
│   │   ├── decisions.py         # Human-review routing
│   │   ├── state.py             # Typed workflow state
│   │   └── workflow.py          # LangGraph definition
│   ├── nodes/
│   │   ├── analysis.py           # Requirement analysis
│   │   ├── document.py           # Input document loading
│   │   ├── evaluation.py         # DeepEval validation
│   │   ├── generation.py         # Structured test-case generation
│   │   ├── human_review.py       # Interrupt and review state
│   │   └── save.py               # Approved JSON persistence
│   ├── prompts/
│   ├── schemas/
│   │   └── test_case.py         # Pydantic test-case models
│   ├── testcases/
│   │   └── TC001.txt             # Example requirement document
│   ├── tests/                    # Unit and workflow tests
│   ├── main.py                   # CLI entry point
│   ├── output/
│   │   └── test_cases.json       # Example generated output
│   └── requirements.txt
├── agent_2_automation_generator/ # Skeleton for automation-code generation
│   ├── README.md
│   ├── config/
│   ├── graph/
│   ├── nodes/
│   ├── output/
│   ├── prompts/
│   ├── schemas/
│   ├── utils/
│   └── tests/
├── .gitignore
└── README.md
```

## Prerequisites

- Python 3.12 or a compatible recent Python version.
- An OpenAI-compatible API key with access to the configured chat model.
- Network access for the LLM and DeepEval evaluation calls.

The project includes a project virtual environment under `agent_1_testcase_generator/.venv/` in the current workspace, but creating a fresh environment is recommended for a new checkout.

## Installation

From the repository root, create and activate a virtual environment:

### Windows PowerShell

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### Windows Command Prompt

```bat
py -3.12 -m venv .venv
.venv\Scripts\activate
```

Install the pinned dependencies:

```powershell
python -m pip install --upgrade pip
python -m pip install -r agent_1_testcase_generator/requirements.txt
```

## Configuration

Copy `agent_1_testcase_generator/.env.example` to `agent_1_testcase_generator/.env`, then replace the placeholder with your own API key. The `.env` file is ignored by Git; do not commit it or place API keys in source code.

For example, in Windows PowerShell from the repository root:

```powershell
Copy-Item agent_1_testcase_generator\.env.example agent_1_testcase_generator\.env
```

Edit the copied file and set `OPENAI_API_KEY` to a key for an account that can access the selected model. `LLM_MODEL` and `MAX_ATTEMPTS` can be adjusted as needed.

`agent_1_testcase_generator/config/settings.py` loads this file and exposes:

- `LLM_MODEL`: model name passed to `ChatOpenAI`; defaults to `gpt-6-luna` when unset.
- `MAX_ATTEMPTS`: maximum number of test-case generation attempts, including retries for missing acceptance-criterion coverage or a failed quality evaluation; defaults to `3`.
- `get_llm()`: creates the configured `ChatOpenAI` client.

When the attempt limit is reached with incomplete traceability or a failed quality check, the workflow ends without saving an approved result.

## Running the example

Run the CLI from the repository root:

```powershell
python -m agent_1_testcase_generator.main
```

The example uses these default paths:

- Input: `agent_1_testcase_generator/testcases/TC001.txt`
- Output: `agent_1_testcase_generator/output/test_cases.json`
- Checkpoint thread: `qa-practice-001`

After generation and evaluation, the program prompts for a review decision:

```text
Enter approve, edit, or reject:
```

For `edit`, it then asks for feedback and regenerates the test case. For `approve`, the JSON is saved. For `reject`, the workflow exits without writing an approved result.

## Input format

Input files are plain UTF-8 text. Markdown-style requirement documents are supported. The example contains a user story, acceptance criteria, test credentials, and an application URL:

```text
### User Story: Login Functionality

**As a** user,
**I want** to log in using my username and password,
**So that** I can securely access the application.

**Acceptance Criteria:**
1. User should be able to enter a username.
2. User should be able to enter a password.
3. Valid credentials should navigate to the dashboard.
```

To process another document, update the input path in `agent_1_testcase_generator/main.py` or invoke `build_graph()` from your own Python entry point with a custom `input_file` and `output_file`.

## Output format

Generated output follows the Pydantic models in `agent_1_testcase_generator/schemas/test_case.py`:

```json
{
  "test_cases": [
    {
      "test_case_id": "TC001",
      "title": "Valid Login Test",
      "test_data": {
        "username": "validUser",
        "password": "validPassword123"
      },
      "steps": [
        "Navigate to the login page",
        "Enter a valid username",
        "Enter a valid password",
        "Click the Login button"
      ],
      "expected_result": "The user is redirected to the dashboard.",
      "actual_result": "",
      "covered_criteria": ["AC1", "AC2", "AC3"]
    }
  ]
}
```

Each `TestCase` contains:

| Field | Type | Description |
| --- | --- | --- |
| `test_case_id` | `string` | Unique identifier for the test case. |
| `title` | `string` | Short descriptive name. |
| `test_data` | `object` | Key-value test data; values are strings. |
| `steps` | `array[string]` | Ordered manual execution steps. |
| `expected_result` | `string` | Expected behavior after execution. |
| `actual_result` | `string` | Blank until the test is executed. |
| `covered_criteria` | `array[string]` | Numbered acceptance-criterion IDs covered by this test case, such as `AC1`. |

## Using the graph programmatically

```python
from agent_1_testcase_generator.graph.workflow import build_graph

workflow = build_graph()
config = {"configurable": {"thread_id": "custom-thread"}}

workflow.invoke(
    {
        "input_file": "path/to/requirements.txt",
        "output_file": "path/to/test_cases.json",
    },
    config=config,
)
```

The initial invocation pauses at the human-review interrupt. Resume it with a LangGraph `Command`:

```python
from langgraph.types import Command

workflow.invoke(
    Command(resume={"decision": "approve", "feedback": ""}),
    config=config,
)
```

Use `decision="edit"` with feedback to regenerate, or `decision="reject"` to terminate without saving.

## Testing

The repository contains unit and workflow tests under `agent_1_testcase_generator/tests/`, covering schemas, generation, evaluation, traceability, persistence, review decisions, and graph routing. Tests use fakes for provider-dependent behavior, so the suite does not require live LLM or DeepEval calls.

Run the available test collection with:

```powershell
python -m pytest agent_1_testcase_generator/tests
```

A full end-to-end run requires configured LLM credentials and may make external model/evaluation calls.

## Extending the project

Common extension points include:

- Add additional input formats in `nodes/document.py`.
- Generate multiple test cases by changing the generation instruction and retaining the `TestCases` list schema.
- Add domain-specific fields to `schemas/test_case.py`.
- Add more evaluation metrics in `nodes/evaluation.py`.
- Replace `MemorySaver` with a durable checkpointer for long-running or multi-user workflows.
- Add a non-interactive review adapter for CI/CD execution.
- Move prompt text from node-local strings into `prompts/prompts.py`.
- Add real unit and integration tests for each node and the conditional routing behavior.

## Security and repository hygiene

- Keep `.env` files and API keys out of version control.
- Treat requirement documents and generated test data as potentially sensitive.
- Review generated test cases before using them against a real application.
- The generator is an assistant for QA authoring; it does not execute browser or API tests.

## License

No license file is currently included. Add a license before distributing the project publicly.
" 
