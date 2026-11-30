# Agent 1 — Test Case Generation Agent Status Report

**Assessment date:** 2026-11-30  
**Scope:** `agent_1_testcase_generator/` and its root-level import-compatibility packages  
**Assessment basis:** Direct inspection of source code, tests, configuration, fixtures, documentation, generated output, and execution of the Agent 1 pytest target.

## Executive status

Agent 1 is an implemented LangGraph workflow for generating structured manual test cases from a UTF-8 requirement document and proving acceptance-criterion coverage. It supports LLM-based requirement analysis, Pydantic-structured generation, DeepEval scoring, human approval/edit/rejection, JSON persistence, and in-memory checkpoint/resume behavior.

The targeted Agent 1 test suite is functional and currently passes:

```text
55 passed in 1.53s
```

The implementation is suitable for local QA-authoring experiments and deterministic unit/workflow testing with fakes. It is not yet a production-grade or independently recoverable service: the checkpointer is in-memory, provider calls remain external, exhausted quality attempts terminate as rejection without a dedicated failure state, and no live-provider end-to-end run was verified during this assessment.

## Status classification

| Area | Status | Evidence-based assessment |
|---|---|---|
| Document loading | Implemented and tested | Reads UTF-8 text from `input_file`; tests cover success, missing path, missing state key, and invalid UTF-8. |
| Requirement analysis | Implemented and unit tested | Calls the configured LLM with an inline prompt; tests verify the returned analysis and prompt content. |
| Structured test generation | Implemented and unit tested | Uses LangChain structured output with the `TestCases` Pydantic model, then validates the serialized result again; schema enforces at least one case, non-empty steps, blank `actual_result`, and explicit `covered_criteria` IDs. |
| DeepEval evaluation | Implemented and unit tested with mocks | Measures answer relevancy, faithfulness grounded in the original user story, and a custom GEval test-case quality metric. Only mocked metric behavior is tested. |
| Acceptance-criterion traceability | Implemented and tested | Extracts numbered criteria, maps each criterion to generated case IDs, flags uncovered/unknown IDs, and gates progression. |
| Evaluation-based routing | Implemented and tested | Traceability must pass before DeepEval; failed traceability or GEval routes back to generation, with exhausted attempts terminating as rejected. |
| Human-in-the-loop pause | Implemented and tested | `langgraph.types.interrupt` pauses the graph; direct tests cover approve, edit, reject, trimming, and default feedback. |
| Approval routing | Implemented and tested | Approval routes to persistence; workflow tests verify the save path. |
| Rejection routing | Implemented and tested | Rejection terminates without saving. |
| Editing/regeneration | Implemented and tested | Edit feedback is checkpointed and passed into the next generation prompt; workflow tests verify regeneration and feedback propagation. |
| JSON persistence | Implemented and tested | Receives generation output already validated against `TestCases`, additionally checks JSON syntax, creates parent directories, and writes approved output. |
| Checkpointing/resume | Implemented and tested within process | Uses LangGraph `MemorySaver`; tests verify interruption, resume, and isolation between thread IDs. Cross-process or durable recovery is not implemented. |
| Full Agent 1 pytest target | Passing | `python -m pytest agent_1_testcase_generator/tests -q -W error` collected and passed 55 tests with no warnings. |
| Coverage measurement | Pending | No coverage command or coverage report was run or found. |
| Live provider integration | Not verified | A real LLM/DeepEval run was not performed; it requires credentials, network access, and a valid configured model. |

## 1. Project architecture

### Main components

1. **Input layer**
   - `agent_1_testcase_generator/testcases/TC001.txt` contains the example login user story, acceptance criteria, credentials, and application URL.
   - `nodes/document.py` loads the configured input file as UTF-8 text.

2. **Workflow state**
   - `graph/state.py` defines `TestState` as a `TypedDict` with `total=False`.
     - State carries the input/output paths, user story, analysis, generated JSON, attempt count, reviewer feedback, decision, nine DeepEval result fields, and five traceability fields.

3. **Processing nodes**
   - `nodes/analysis.py` sends the user story to the configured chat model for requirement analysis.
   - `nodes/generation.py` creates structured test-case data using the `TestCases` Pydantic schema.
   - `nodes/traceability.py` extracts numbered acceptance criteria and maps them to generated test-case IDs.
   - `nodes/evaluation.py` calculates answer relevancy, requirement-grounded faithfulness, and custom test-case quality using DeepEval.
   - `nodes/human_review.py` pauses for reviewer input using LangGraph interrupt semantics.
   - `nodes/save.py` validates and writes approved JSON.

4. **Graph orchestration**
    - `graph/workflow.py` builds a `StateGraph`, registers seven nodes, defines traceability and evaluation gates, defines human-review conditional edges, and compiles with `MemorySaver`.
   - `graph/decisions.py` normalizes review decisions into the graph route names.

5. **Runtime entry point**
   - `main.py` uses the fixed example input/output paths, invokes the graph with thread ID `qa-practice-001`, reads the graph state, and interactively resumes the graph until no next node remains.

6. **Configuration and model access**
   - `config/settings.py` loads `agent_1_testcase_generator/.env` with `python-dotenv` and creates a `ChatOpenAI` client.
   - Root-level packages such as `config`, `graph`, `nodes`, `prompts`, and `schemas` provide compatibility imports that point to the Agent 1 package.

### LangGraph workflow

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
  |------------- uncovered criteria ----------> generate_test_cases
  |------------- traceability exhausted ------> END (rejected)
   |
   v
validate_test_cases
  |------------- quality failure -------------> generate_test_cases
  |------------- quality exhausted ------------> END (rejected)
  |
  v
human_review
  |------------- approve/approved ------------> save_test_cases --> END
  |------------- edit -------------------------> generate_test_cases
  |------------- reject/rejected --------------> END
```

### Execution flow

1. `main.py` creates the compiled graph and a configurable thread ID.
2. The initial invocation supplies `input_file` and `output_file`.
3. `load_document` reads the requirement document and returns `user_story`.
4. `analyze_requirements` constructs an inline prompt and returns `analysis` from `response.content`.
5. `generate_test_cases` requests structured output matching `TestCases`, validates the serialized result against the Pydantic schema, increments `attempts`, and returns validated JSON containing one or more cases with `covered_criteria` IDs. It refuses to start when the attempt budget is exhausted.
6. `trace_test_cases` extracts numbered acceptance criteria, builds a criterion-to-test-case mapping, and returns uncovered and unknown criterion IDs.
7. `route_after_traceability` sends incomplete coverage back to generation with traceability feedback, sends complete coverage to evaluation, and terminates as rejected when coverage remains incomplete at the attempt limit.
8. `validate_test_cases` creates an `LLMTestCase` using the original story and generated JSON, uses the original story as faithfulness context, and runs relevancy, faithfulness, and custom GEval quality metrics.
9. `route_after_evaluation` sends failed quality results back to `generate_test_cases` with the quality reason, sends passing results to `human_review`, and terminates as rejected when quality still fails at the attempt limit.
10. `human_review` interrupts execution. The caller resumes using `Command(resume={"decision": ..., "feedback": ...})`.
11. `route_after_review` maps the decision to `approved`, `edit`, or `rejected`.
12. Approval calls `save_test_cases`; edit loops back to generation; rejection reaches `END` without saving.
13. The CLI repeats review input while the checkpointed graph exposes a non-empty `snapshot.next`.

## 2. Implemented features

### Document loading — implemented and tested

`nodes/document.py` uses `Path(state["input_file"]).read_text(encoding="utf-8")` and returns `{"user_story": document}`.

Supported behavior verified by tests:

- Reads a real UTF-8 requirement file.
- Propagates `FileNotFoundError` for a missing file.
- Propagates `KeyError` when `input_file` is absent.
- Propagates `UnicodeDecodeError` for invalid UTF-8.

The implementation is intentionally limited to plain text/Markdown-like content. There is no PDF, DOCX, HTML, repository, or remote-document loader.

### Requirement analysis — implemented and unit tested

`nodes/analysis.py` calls `get_llm().invoke(prompt)` and stores `response.content` as `analysis`.

The prompt requests:

- Main user goal.
- Expected behavior.
- Acceptance criteria.
- Important edge cases.
- No invented requirements.
- Clearly labeled assumptions.

Tests use `FakeLLM` and verify both the returned analysis and important prompt content. No test makes a real model call.

### Test-case generation — implemented and unit tested

`nodes/generation.py`:

- Uses LangChain structured output with the `TestCases` Pydantic model.
- Requests test cases covering every acceptance criterion and requires each case to list covered criterion IDs such as `AC1` and `AC2`.
- Allows one or more cases so separate acceptance criteria can be represented by separate cases.
- Requests that `actual_result` remain blank.
- Uses traceability feedback before quality feedback when regenerating.
- Serializes the response through `model_dump_json(indent=2)`.
- Re-validates the serialized JSON with `TestCases.model_validate_json(...)` before returning it.
- Increments `attempts` from the current state.
- Stops with `RuntimeError` when `MAX_ATTEMPTS` has already been reached.
- Displays the configured attempt limit instead of a hard-coded `/3`.


The Pydantic schema is defined in `schemas/test_case.py`:

- `TestCase.test_case_id: str`
- `TestCase.title: str`
- `TestCase.test_data: Dict[str, str]`
- `TestCase.steps: List[str]`
- `TestCase.expected_result: str`
- `TestCase.actual_result: str`
- `TestCase.covered_criteria: List[str]`
- `TestCases.test_cases: List[TestCase]` with at least one case.

The schema now enforces at least one case, at least one step, non-blank step values, and a blank `actual_result`. The generation node validates the model's serialized JSON against these constraints before returning state.

### Acceptance-criterion traceability — implemented and tested

`nodes/traceability.py`:

- Extracts numbered criteria from an `Acceptance Criteria` section as IDs such as `AC1`, `AC2`, and `AC3`.
- Validates generated JSON through `TestCases`.
- Maps each known criterion ID to the generated test-case IDs that declare it in `covered_criteria`.
- Reports `uncovered_criteria`, unknown criterion IDs, a human-readable reason, and `traceability_pass`.
- Treats documents without numbered acceptance criteria as having no traceability failure.

The workflow runs this node before DeepEval. Incomplete coverage regenerates test cases with the traceability reason; coverage that remains incomplete at `MAX_ATTEMPTS` terminates as rejected.

### DeepEval evaluation and quality gate — implemented and unit tested with mocks

`nodes/evaluation.py` creates one `LLMTestCase` with:

- `input=state["user_story"]`
- `actual_output=state["test_cases"]`
- `retrieval_context=[state["user_story"]]`

Faithfulness is therefore grounded in the original requirement rather than the LLM's own analysis. The node measures:

- `AnswerRelevancyMetric(threshold=0.7, model=MODEL_NAME, include_reason=True)` as a diagnostic.
- `FaithfulnessMetric(threshold=0.7, model=MODEL_NAME, include_reason=True)` as a diagnostic grounded in the requirement.
- `GEval(name="Test Case Quality", threshold=0.7, async_mode=False, ...)` as the workflow quality gate.

The GEval criteria require coverage of every acceptance criterion, atomic/executable steps, and specific/verifiable expected results, while disallowing behavior not present in the original requirement.

The node returns nine state fields: score, reason, and pass flag for each of the three metrics. `route_after_evaluation` sends `quality_pass=False` back to generation and includes `quality_reason` in the next generation prompt. Passing quality proceeds to human review.

The evaluation test verifies requirement-grounded context and the state-to-metric mapping. It replaces DeepEval classes with mocks, so provider behavior, metric scoring, and network failures are not verified.

### HITL review, approval, rejection, and editing — implemented and workflow tested

`nodes/human_review.py` calls `interrupt("Enter approve, edit, or reject with optional feedback")`. On resume it:

- Trims and lowercases `decision`.
- Trims `feedback`.
- Defaults missing feedback to an empty string.

`graph/decisions.py` maps accepted values as follows:

| Review value | Graph route |
|---|---|
| `approve` | `approved` |
| `approved` | `approved` |
| `edit` | `edit` |
| `reject` | `rejected` |
| `rejected` | `rejected` |

Unsupported values raise `ValueError`.

Workflow tests verify:

- Approval reaches `save_test_cases` and writes output.
- Rejection terminates without saving.
- Edit returns to generation, carries feedback, and reaches validation again.
- An interrupted graph can resume with `Command`.
- Different thread IDs preserve separate checkpointed state.

The CLI validates the three interactive values before resuming, but direct graph callers can still provide malformed interrupt payloads and receive runtime errors.

### Persistence — implemented and tested

`nodes/save.py`:

1. Reads `output_file` and `test_cases` from state.
2. Creates missing parent directories.
3. Calls `json.loads(state["test_cases"])` before writing.
4. Writes the original JSON string as UTF-8.
5. Returns the output path.

Generated output is already validated against `TestCases` before it reaches persistence. The save node additionally validates JSON syntax before the output file is created or overwritten.

### Checkpointing — implemented and tested within a process

`graph/workflow.py` compiles the graph with `langgraph.checkpoint.memory.MemorySaver`. Tests verify pause/resume behavior and that two thread IDs do not share output-path state.

This is process-local memory checkpointing. There is no database, file-backed checkpoint, remote checkpointer, retention policy, or recovery mechanism after process termination.

## 3. Testing implementation and coverage

### Test execution performed

Command executed:

```powershell
python -m pytest agent_1_testcase_generator/tests -q -W error
```

Result:

```text
55 passed in 1.53s
```

No external LLM or DeepEval provider call was made by this test run. The golden quality suite is deterministic and validates curated outputs against explicit requirement properties; the traceability suite validates criterion extraction and coverage mapping; neither measures live model quality.

### Node-level tests

| Test file | Tests | Coverage provided |
|---|---:|---|
| `tests/test_nodes.py` | 4 | Document success, missing file, missing input key, invalid UTF-8. |
| `tests/test_analysis.py` | 2 | Analysis result mapping and prompt content using `FakeLLM`. |
| `tests/test_generation.py` | 8 | Normal generation, reviewer feedback, quality-evaluator feedback, attempt increment, max-attempt stop, missing analysis, schema validation failure, and LLM failure propagation. |
| `tests/test_evaluation.py` | 1 | Requirement-grounded context, DeepEval metric construction/invocation, custom GEval output, and nine returned evaluation fields using mocks. |
| `tests/test_schema.py` | 5 | At least one case, multiple-case support, non-empty steps, non-blank step values, blank `actual_result`, and blank default. |
| `tests/test_golden_quality.py` | 5 | Five curated requirement/output pairs checked for requirement terms, non-empty steps, expected results, and blank `actual_result`. |
| `tests/test_traceability.py` | 4 | Numbered criterion extraction, complete mapping, uncovered criteria, and unknown criterion IDs. |
| `tests/test_save.py` | 4 | Valid JSON write, directory creation, invalid JSON before write, write failure propagation. |
| `tests/test_human_review.py` | 3 | Approval normalization, edit feedback, rejection with missing feedback. |
| **Node/schema/golden total** | **36** | Functional unit, traceability, and deterministic output-property coverage using focused fakes and temporary filesystem paths. |

### Graph and routing tests

| Test file | Tests | Coverage provided |
|---|---:|---|
| `tests/test_decisions.py` | 5 | Quality pass/fail routing, quality attempt cap, reviewer edit attempt cap, and approval normalization. |
| `tests/test_workflow.py` | 8 | Graph compilation, seven-node registration, normal edges, traceability targets, quality-gate targets including `END`, and human-decision route destinations. |
| `tests/test_workflow_decisions.py` | 5 | Approval save path, rejection termination, edit/regeneration path, checkpoint pause/resume, and thread-ID state separation. |
| **Graph/workflow total** | **18** | Structural, bounded traceability/quality-gate, and decision-path coverage with workflow node fakes. |

### Test doubles and fixtures

`tests/fakes/` contains separate fake modules for:

- Analysis responses and LLM behavior.
- Structured-generation responses.
- Invalid-generation responses.
- Generation LLM failures.
- Workflow node recording and feedback capture.

This keeps provider-independent unit tests from making model or evaluation calls. The workflow decision tests replace the non-review workflow nodes with recorders but exercise LangGraph checkpointing and actual conditional workflow behavior.

### Coverage gaps in the current tests

The 55 passing tests do not establish complete branch or line coverage. No coverage report was generated. Specific gaps include:

- No direct test for every accepted `route_after_review` input (`approved`, `edit`, `reject`, `rejected`) or unsupported decision error.
- No direct test for missing/non-string response data in `human_review`.
- No evaluation error-path tests for missing state, metric failure, provider failure, or GEval failure.
- No save tests for permission errors, encoding failures, invalid paths, or overwrite behavior after a previous valid file.
- No test verifies the structured-output schema and `method="function_calling"` arguments explicitly at the LLM wrapper boundary.
- No real-provider integration test for `ChatOpenAI` or DeepEval.
- The golden suite checks curated output properties and the traceability suite checks numbered criteria, but neither scores live LLM outputs or compares model versions over time.
- No complete live graph test using the real document, model, metrics, interrupt interaction, and output file together.
- No test of CLI input handling in `main.py`.
- No test of process restart or checkpoint recovery.

## 4. Technical stack

### Runtime and application libraries

The pinned `agent_1_testcase_generator/requirements.txt` contains a complete environment-style dependency list. The directly relevant stack is:

- Python 3.12-compatible runtime.
- LangGraph `1.2.12` for `StateGraph`, `MemorySaver`, `interrupt`, `Command`, and graph execution.
- LangChain `1.4.2` and LangChain Core `1.6.4` for model integration abstractions.
- `langchain-openai 1.6.4` for `ChatOpenAI`.
- OpenAI client `3.19.0` as the provider client dependency.
- Pydantic `2.13.5` for generated test-case schemas and structured model output.
- DeepEval `4.2.8` for answer relevancy, faithfulness, and GEval test-case quality metrics.
- `python-dotenv 1.2.3` for loading the package-local `.env` file.
- `pathlib` and standard-library `json` for filesystem access and output validation.

The requirements file also includes supporting LangChain/LangGraph packages, Chroma, Ollama integration, telemetry/OpenTelemetry packages, document utilities, and other transitive or environment packages. Their presence in requirements does not establish that Agent 1 currently uses them.

### Testing stack

- pytest `8.4.2`.
- pytest-asyncio, pytest-xdist, pytest-repeat, and pytest-rerunfailures are installed/pinned, although the inspected Agent 1 tests are synchronous and do not demonstrate use of all of these plugins.
- `pytest.ini` sets `asyncio_default_fixture_loop_scope = function`.
- Tests use `monkeypatch`, `tmp_path`, parametrization, standard mocks, and dedicated fake modules.

### Model configuration

`config/settings.py` loads:

- `LLM_MODEL` from `.env`, defaulting in code to `gpt-6-luna` when unset.
- `MAX_ATTEMPTS` from `.env`, defaulting in code to `3`.

`get_llm()` returns `ChatOpenAI(model=MODEL_NAME)`. The actual local `.env` values and provider availability were not reported because the file is environment-specific and ignored by Git; a live provider configuration was not verified.

DeepEval receives the same `MODEL_NAME` for all three metrics. GEval runs synchronously so its pass/fail result is available for graph routing.

## 5. Current capabilities

Based on executable code and the passing tests, Agent 1 can currently:

- Load a plain UTF-8 requirement document from a local path.
- Analyze the document with an OpenAI-compatible chat model.
- Produce Pydantic-shaped test-case JSON through LangChain structured output.
- Generate one or more structured test cases covering declared acceptance criteria.
- Map every numbered acceptance criterion to one or more generated test-case IDs.
- Regenerate when traceability is incomplete, using uncovered/unknown criterion feedback.
- Calculate answer relevancy and requirement-grounded faithfulness diagnostics.
- Evaluate test-case quality with custom GEval criteria covering acceptance-criteria coverage, atomic steps, and verifiable expected results.
- Regenerate automatically when the GEval quality gate fails, using the evaluator reason as generation feedback.
- Pause at a human-review interrupt.
- Accept approval, edit, or rejection decisions through the CLI or graph resume command.
- Save approved JSON after syntax validation.
- Stop without saving when rejected.
- Resume interrupted execution using an in-memory checkpoint and a thread ID.
- Keep concurrently checkpointed thread IDs separate within the same process.
- Run a provider-independent 55-test unit/workflow suite successfully.

The checked-in example output is a syntactically valid JSON document containing one `TC001` test case. Its presence demonstrates an output artifact exists, but it does not independently prove that a fresh live run succeeded under the current environment.

## 6. Known limitations and technical debt

### Workflow and reliability

- `MemorySaver` is volatile and process-local. A process restart loses suspended workflow state.
- There is no durable checkpoint backend, checkpoint cleanup policy, or multi-process recovery.
- There is no failure recovery path around document I/O, LLM calls, structured parsing, DeepEval, interrupt payloads, or output writing.
- There are no explicit retry policies on graph nodes or provider calls.
- `MAX_ATTEMPTS` bounds generation, quality-regeneration, and reviewer-edit loops, but the policy terminates failed quality as rejected rather than exposing a dedicated failure state.
- Provider calls do not have backoff or retry policies; attempt counting only bounds workflow regeneration.
- There is no separate audit trail explaining whether termination came from rejection or exhausted quality attempts.
- Only the custom GEval `quality_pass` field gates workflow progress; relevancy and faithfulness remain diagnostic fields and do not independently block output.

### Validation and domain behavior

- `TestCases` enforces at least one generated case, non-empty steps, non-blank step values, and blank `actual_result`; broader semantic validation remains evaluator-driven.
- Traceability currently recognizes numbered criteria inside an `Acceptance Criteria` section; unnumbered prose criteria are not automatically extracted.
- `save_test_cases` relies on generation-time Pydantic validation and additionally validates JSON syntax; it does not independently re-parse the JSON into `TestCases`.
- The application does not execute browser, API, or manual test steps; it only authors test cases.
- The loader supports local text input only.
- Prompt text is embedded in `analysis.py` and `generation.py`; `prompts/prompts.py` contains no project-specific prompt implementation.
- The example requirement contains multiple acceptance criteria, including invalid credentials and Forgot Password behavior; traceability now requires generated cases to declare coverage for each numbered criterion.
- The schema requires `actual_result` to be blank for generated cases, and the validator enforces that constraint.

### Human review and CLI

- `main.py` is interactive and not suitable for unattended CI/CD execution without an adapter.
- The CLI validates input choices, but `human_review` and direct graph callers do not validate the response shape before calling `.strip()`.
- The CLI uses fixed example paths and a fixed default thread ID; custom programmatic invocation is required for reusable execution.
- There is no reviewer identity, audit record, timestamp, decision history, or feedback persistence beyond current graph state.

### Observability and security posture

- Logging is implemented with `print`, not structured logging or configurable log levels.
- There are no metrics, tracing conventions, correlation IDs, model latency records, token usage records, or evaluation trend storage in the Agent 1 code.
- Requirement documents and generated test data may contain credentials or sensitive application details; the implementation does not provide redaction or access control.
- `.env`, virtual environments, caches, and DeepEval data are ignored by `.gitignore`, but no broader data-retention or secret-scanning control is implemented in the inspected Agent 1 code.

### Documentation consistency

The root `README.md` and `NODE_LEVEL_UNIT_TESTING.md` contain stale statements that tests are placeholders and that functional coverage does not exist. The current test files and the executed result contradict those statements. The status report is based on the code and test execution, not those outdated descriptions.

## 7. Pending work

The immediate verification backlog is:

1. Generate a formal coverage report for `agent_1_testcase_generator` and review uncovered branches.
2. Run the complete repository test command, if one is established outside the Agent 1 target; this assessment verified only `agent_1_testcase_generator/tests`.
3. Add regression coverage for all remaining routing aliases and unsupported decisions.
4. Add node-level failure tests for evaluation, human-review payloads, file permissions, and provider failures.
5. Add a deterministic end-to-end graph test with all external providers replaced by controlled fakes, including the real document, generation, traceability gate, quality gate, and save node.
6. Extend traceability extraction to support unnumbered or alternate acceptance-criteria formats if those inputs are in scope.
7. Add a separately managed live integration/evaluation profile for real LLM and DeepEval calls, with credentials and network requirements explicit.
8. Reconcile `README.md` and `NODE_LEVEL_UNIT_TESTING.md` with the current test implementation, multi-case schema, traceability gate, bounded loops, and quality-gated evaluation flow.
9. Confirm the supported model/provider configuration in a controlled environment; the actual local provider configuration was not verified during this report.

## 8. Next-phase hardening items

These are implementation-phase items for making the workflow production-ready rather than claims that they already exist:

- **Failure recovery:** Add explicit error boundaries and stateful failure outcomes for file, model, parsing, evaluation, interrupt, and persistence failures.
- **Advanced retries:** Add bounded, configurable retries with backoff for transient provider/evaluation failures and a clear distinction between retryable and terminal errors.
- **Attempt policy:** Decide whether exhausted quality attempts should expose a dedicated failure route instead of the current rejected terminal path.
- **Durable persistence:** Replace or supplement `MemorySaver` with a durable checkpointer suitable for process restart and multi-worker execution.
- **Output validation:** Consider independently re-validating persisted JSON against `TestCases` in `save_test_cases` for defense in depth.
- **Evaluation policy:** Decide whether relevancy and faithfulness should also gate regeneration or remain diagnostics, then add tests for that policy.
- **Observability:** Introduce structured logs, workflow/run IDs, node duration and failure metrics, model metadata, evaluation results, and review audit events.
- **Non-interactive review:** Provide a CI/CD-compatible review adapter that can supply decisions and feedback without `input()`.
- **Prompt/configuration separation:** Move prompt templates into the prompts package and make model, thresholds, and generation policy explicit configuration.
- **Security hardening:** Redact sensitive inputs in logs, protect generated artifacts, and define handling rules for credentials found in requirement documents.
- **Regression strategy:** Add deterministic fixtures for representative requirement types and run unit, workflow, integration, and provider-contract suites separately.

## 9. Important file structure

```text
Agentic_QA/
├── AGENT_1_STATUS.md                         # This report
├── README.md                                 # Root project documentation; partly stale on testing status
├── .gitignore                                # Ignores .env, .venv, caches, DeepEval data, .commandcode
├── agent_1_testcase_generator/
│   ├── __init__.py
│   ├── main.py                              # Interactive CLI entry point
│   ├── pytest.ini                            # pytest configuration
│   ├── requirements.txt                      # Pinned environment dependency list
│   ├── .env                                  # Local ignored provider configuration
│   ├── NODE_LEVEL_UNIT_TESTING.md            # Test preparation notes; partly stale
│   ├── config/
│   │   ├── __init__.py
│   │   └── settings.py                       # dotenv loading, model, attempts, ChatOpenAI
│   ├── graph/
│   │   ├── __init__.py
│   │   ├── state.py                          # TestState TypedDict
│   │   ├── decisions.py                      # Review decision normalization/routing
│   │   └── workflow.py                        # LangGraph StateGraph and MemorySaver
│   ├── nodes/
│   │   ├── __init__.py
│   │   ├── document.py                        # Document loading
│   │   ├── analysis.py                        # Requirement analysis
│   │   ├── generation.py                      # Structured test generation
│   │   ├── traceability.py                    # Acceptance-criterion extraction and mapping
│   │   ├── evaluation.py                      # DeepEval validation
│   │   ├── human_review.py                    # HITL interrupt
│   │   └── save.py                            # Approved JSON persistence
│   ├── prompts/
│   │   └── __init__.py                        # No active prompt implementation in package
│   ├── schemas/
│   │   ├── __init__.py
│   │   └── test_case.py                       # TestCase and TestCases Pydantic models
│   ├── testcases/
│   │   └── TC001.txt                          # Example login requirements
│   ├── output/
│   │   └── test_cases.json                    # Example generated output
│   └── tests/
│       ├── test_nodes.py                      # Document node tests
│       ├── test_analysis.py                   # Analysis node tests
│       ├── test_generation.py                 # Generation node and attempt-limit tests
│       ├── test_evaluation.py                 # Evaluation node tests
│       ├── test_schema.py                     # Pydantic output constraints
│       ├── test_golden_quality.py             # Golden output-property regression suite
│       ├── test_traceability.py               # Acceptance-criterion coverage tests
│       ├── test_save.py                       # Persistence node tests
│       ├── test_human_review.py               # HITL node tests
│       ├── test_decisions.py                  # Decision function tests
│       ├── test_workflow.py                   # Graph structure and quality-gate tests
│       ├── test_workflow_decisions.py         # Approval/edit/rejection/checkpoint tests
│       └── fakes/                             # Provider and workflow test doubles
├── config/settings.py                         # Root compatibility re-export
├── graph/workflow.py                          # Root compatibility re-export
├── graph/decisions.py                         # Root compatibility re-export
├── graph/state.py                             # Root compatibility re-export/module mirror
├── nodes/*.py                                 # Root compatibility modules
├── prompts/prompts.py                         # Root prompt compatibility re-export
└── schemas/test_case.py                       # Root schema compatibility module
```

## Verification boundary

I verified source behavior by inspection and executed the Agent 1 test target successfully. I did not verify API credentials, the actual model named in the local `.env`, live DeepEval scoring, cross-process checkpoint recovery, production deployment behavior, security controls outside the inspected files, or a repository-wide test command beyond the Agent 1 test directory.
