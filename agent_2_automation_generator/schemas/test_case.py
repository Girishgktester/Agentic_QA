from typing import Dict, List
from pydantic import BaseModel, ConfigDict, Field


class TestCase(BaseModel):
    model_config = ConfigDict(extra="forbid")

    test_case_id: str
    title: str
    test_data: Dict[str, str]
    steps: List[str] = Field(min_length=1)
    expected_result: str
    actual_result: str = ""


class TestCases(BaseModel):
    model_config = ConfigDict(extra="forbid")

    test_cases: List[TestCase] = Field(min_length=1)