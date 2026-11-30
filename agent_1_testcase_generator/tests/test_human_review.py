from agent_1_testcase_generator.graph.decisions import route_after_review
from agent_1_testcase_generator.nodes.human_review import human_review


class TestHumanReviewNode:
    def test_human_review_returns_decision_and_feedback(self, monkeypatch):
        monkeypatch.setattr(
            "agent_1_testcase_generator.nodes.human_review.interrupt",
            lambda message: {
                "decision": " approve ",
                "feedback": " Looks good ",
            },
        )

        result = human_review({})

        print(f"Human review result: {result}")

        assert result == {
            "decision": "approve",
            "feedback": "Looks good",
        }

    def test_human_review_edit(self, monkeypatch):
        monkeypatch.setattr(
            "agent_1_testcase_generator.nodes.human_review.interrupt",
            lambda message: {
                "decision": "edit",
                "feedback": "Add negative login scenarios",
            },
        )

        result = human_review({})

        assert result == {
            "decision": "edit",
            "feedback": "Add negative login scenarios",
        }

    def test_human_review_reject(self, monkeypatch):
        monkeypatch.setattr(
            "agent_1_testcase_generator.nodes.human_review.interrupt",
            lambda message: {"decision": "reject"},
        )

        result = human_review({})

        assert result == {
            "decision": "reject",
            "feedback": "",
        }


class TestReviewRouting:
    def test_route_after_review_approves_review(self):
        result = route_after_review({"decision": " APPROVE "})

        print(f"Review route: {result}")

        assert result == "approved"
