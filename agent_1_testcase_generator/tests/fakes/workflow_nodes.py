import json


class WorkflowNodeRecorder:
    def __init__(self, save_node):
        self.calls = []
        self.feedbacks = []
        self.save_node = save_node

    def load_document(self, state):
        self.calls.append("load_document")
        return {"user_story": "The user should be able to log in."}

    def analyze_requirements(self, state):
        self.calls.append("analyze_requirements")
        return {"analysis": "The user can log in with valid credentials."}

    def generate_test_cases(self, state):
        self.calls.append("generate_test_cases")
        self.feedbacks.append(state.get("feedback", ""))
        return {
            "test_cases": json.dumps(
                {"test_cases": [{"test_case_id": "TC001"}]}
            ),
            "attempts": 1,
        }

    def trace_test_cases(self, state):
        self.calls.append("trace_test_cases")
        return {
            "acceptance_criteria": {},
            "criterion_coverage": {},
            "uncovered_criteria": [],
            "traceability_reason": "No numbered acceptance criteria were found.",
            "traceability_pass": True,
        }

    def validate_test_cases(self, state):
        self.calls.append("validate_test_cases")
        return {
            "relevancy_score": 1.0,
            "relevancy_reason": "Relevant",
            "relevancy_pass": True,
            "faithfulness_score": 1.0,
            "faithfulness_reason": "Faithful",
            "faithfulness_pass": True,
            "quality_score": 1.0,
            "quality_reason": "High quality",
            "quality_pass": True,
        }

    def save_test_cases(self, state):
        self.calls.append("save_test_cases")
        return self.save_node(state)
