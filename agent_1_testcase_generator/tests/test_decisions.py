from agent_1_testcase_generator.graph.decisions import (
    route_after_evaluation,
    route_after_review,
)


class TestEvaluationRouting:
    def test_route_after_evaluation_passes_to_human_review(self):
        assert route_after_evaluation({"quality_pass": True}) == "human_review"

    def test_route_after_evaluation_failure_regenerates(self):
        assert route_after_evaluation({"quality_pass": False, "attempts": 1}) == "generate_test_cases"

    def test_route_after_evaluation_stops_regeneration_at_max_attempts(self, monkeypatch):
        monkeypatch.setattr(
            "agent_1_testcase_generator.graph.decisions.MAX_ATTEMPTS",
            3,
        )

        assert route_after_evaluation({"quality_pass": False, "attempts": 3}) == "rejected"


class TestReviewRouting:
    def test_route_after_review_approves_review(self):
        result = route_after_review({"decision": " APPROVE "})

        print(f"Review route: {result}")

        assert result == "approved"

    def test_route_after_review_rejects_edit_at_max_attempts(self, monkeypatch):
        monkeypatch.setattr(
            "agent_1_testcase_generator.graph.decisions.MAX_ATTEMPTS",
            3,
        )

        assert route_after_review({"decision": "edit", "attempts": 3}) == "rejected"
