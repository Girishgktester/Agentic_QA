from typing import TypedDict

from schemas.test_case import TestCase


class Agent2State(TypedDict, total=False):

    # Input
    input_file: str
    app_url: str
    playwright_project_path: str

    # Test cases
    test_cases: list[TestCase]

    # Page analysis
    page_snapshot: str

    # Code generation
    test_code: str
    automated_output_file: str
    deepeval_results: dict
    deepeval_error: str

    # Execution
    run_result: str
    passed: bool

    # Retry and feedback
    automation_attempts: int
    decision: str
    feedback: str

    # Workflow
    status: str
    error: str