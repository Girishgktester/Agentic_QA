import pytest
from pydantic import ValidationError

from agent_1_testcase_generator.schemas.test_case import TestCases as CasesModel


VALID_CASE = {
    "test_case_id": "TC001",
    "title": "Valid login",
    "test_data": {"username": "Admin", "password": "admin123"},
    "steps": ["Open the login page", "Enter valid credentials", "Click Login"],
    "expected_result": "The dashboard is displayed.",
    "actual_result": "",
}


class TestTestCasesSchema:
    def test_requires_at_least_one_case(self):
        with pytest.raises(ValidationError):
            CasesModel(test_cases=[])

    def test_allows_multiple_cases_for_coverage(self):
        result = CasesModel(test_cases=[VALID_CASE, VALID_CASE])

        assert len(result.test_cases) == 2

    def test_requires_non_empty_steps(self):
        invalid_case = {**VALID_CASE, "steps": []}

        with pytest.raises(ValidationError):
            CasesModel(test_cases=[invalid_case])

    def test_rejects_blank_step_values(self):
        invalid_case = {**VALID_CASE, "steps": [" "]}

        with pytest.raises(ValidationError):
            CasesModel(test_cases=[invalid_case])

    def test_requires_blank_actual_result(self):
        invalid_case = {**VALID_CASE, "actual_result": "Observed dashboard"}

        with pytest.raises(ValidationError):
            CasesModel(test_cases=[invalid_case])

    def test_defaults_actual_result_to_blank(self):
        case_without_actual_result = {
            key: value for key, value in VALID_CASE.items() if key != "actual_result"
        }

        result = CasesModel(test_cases=[case_without_actual_result])

        assert result.test_cases[0].actual_result == ""
