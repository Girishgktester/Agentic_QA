from typing import Dict, List

from pydantic import BaseModel, Field, field_validator


class TestCase(BaseModel):
    test_case_id: str
    title: str
    test_data: Dict[str, str]
    steps: List[str] = Field(min_length=1)
    expected_result: str
    actual_result: str = ""
    covered_criteria: List[str] = Field(default_factory=list)

    @field_validator("steps")
    @classmethod
    def steps_must_not_be_blank(cls, value: List[str]) -> List[str]:
        if any(not step.strip() for step in value):
            raise ValueError("steps must contain non-empty values")
        return value

    @field_validator("actual_result")
    @classmethod
    def actual_result_must_be_blank(cls, value: str) -> str:
        if value.strip():
            raise ValueError("actual_result must be blank for generated test cases")
        return value


class TestCases(BaseModel):
    test_cases: List[TestCase] = Field(min_length=1)
