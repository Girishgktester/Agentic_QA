from agent_1_testcase_generator.nodes.traceability import (
    extract_acceptance_criteria,
    trace_test_cases,
)


REQUIREMENT = """
### User Story: Login

**Acceptance Criteria:**
1. Valid credentials navigate to the dashboard.
2. Invalid credentials display an error message.
3. Forgot Password opens the reset page.
"""


class TestTraceability:
    def test_extract_acceptance_criteria(self):
        assert extract_acceptance_criteria(REQUIREMENT) == {
            "AC1": "Valid credentials navigate to the dashboard.",
            "AC2": "Invalid credentials display an error message.",
            "AC3": "Forgot Password opens the reset page.",
        }

    def test_trace_test_cases_maps_every_criterion(self):
        result = trace_test_cases(
            {
                "user_story": REQUIREMENT,
                "test_cases": (
                    '{"test_cases": ['
                    '{"test_case_id":"TC001","title":"Valid","test_data":{},'
                    '"steps":["Login"],"expected_result":"Dashboard",'
                    '"covered_criteria":["AC1"]},'
                    '{"test_case_id":"TC002","title":"Invalid","test_data":{},'
                    '"steps":["Login"],"expected_result":"Error",'
                    '"covered_criteria":["AC2","AC3"]}'
                    ']}'
                ),
            }
        )

        assert result["traceability_pass"] is True
        assert result["uncovered_criteria"] == []
        assert result["criterion_coverage"] == {
            "AC1": ["TC001"],
            "AC2": ["TC002"],
            "AC3": ["TC002"],
        }

    def test_trace_test_cases_flags_uncovered_criteria(self):
        result = trace_test_cases(
            {
                "user_story": REQUIREMENT,
                "test_cases": (
                    '{"test_cases": [{"test_case_id":"TC001","title":"Valid",'
                    '"test_data":{},"steps":["Login"],'
                    '"expected_result":"Dashboard","covered_criteria":["AC1"]}]}'
                ),
            }
        )

        assert result["traceability_pass"] is False
        assert result["uncovered_criteria"] == ["AC2", "AC3"]
        assert "AC2" in result["traceability_reason"]

    def test_trace_test_cases_flags_unknown_criteria_ids(self):
        result = trace_test_cases(
            {
                "user_story": REQUIREMENT,
                "test_cases": (
                    '{"test_cases": [{"test_case_id":"TC001","title":"Valid",'
                    '"test_data":{},"steps":["Login"],'
                    '"expected_result":"Dashboard","covered_criteria":["AC9"]}]}'
                ),
            }
        )

        assert result["traceability_pass"] is False
        assert "AC9" in result["traceability_reason"]
