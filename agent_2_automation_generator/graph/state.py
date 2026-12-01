from typing import TypedDict, List, Optional, Dict, Any
from ..schemas.test_case import TestCase


class Agent2State(TypedDict, total=False):

    # Input
    input_file: str
    app_url: str
    playwright_project_path: str

    # Test cases
    test_cases: List[TestCase]

    # Page analysis
    page_snapshot: str

    # Code generation
    test_code: str
    generated_test_path: str
    automated_output_file: str

    # Execution
    run_result: Dict[str, Any]
    passed: bool

    # Retry and feedback
    automation_attempts: int
    decision: str
    feedback: str

    # Workflow
    status: str
    error: Optional[str]