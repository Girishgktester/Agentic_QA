from agent_1_testcase_generator.graph.decisions import route_after_review


class TestReviewRouting:
    def test_route_after_review_approves_review(self):
        result = route_after_review({"decision": " APPROVE "})

        print(f"Review route: {result}")

        assert result == "approved"
