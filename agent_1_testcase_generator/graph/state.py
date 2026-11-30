from typing import TypedDict


from typing import TypedDict


class TestState(TypedDict, total=False):
    input_file: str
    user_story: str
    output_file: str
    analysis: str
    test_cases: str
    attempts: int
    feedback: str
    decision: str
    relevancy_score: float
    relevancy_reason: str
    relevancy_pass: bool
    faithfulness_score: float
    faithfulness_reason: str
    faithfulness_pass: bool
    quality_score: float
    quality_reason: str
    quality_pass: bool
    acceptance_criteria: dict[str, str]
    criterion_coverage: dict[str, list[str]]
    uncovered_criteria: list[str]
    traceability_reason: str
    traceability_pass: bool
