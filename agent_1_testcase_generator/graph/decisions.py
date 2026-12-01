from config.settings import MAX_ATTEMPTS
from graph.state import TestState


def route_after_traceability(state: TestState) -> str:
    if state["traceability_pass"]:
        return "validate_test_cases"
    if state.get("attempts", 0) >= MAX_ATTEMPTS:
        return "rejected"
    return "generate_test_cases"


def route_after_evaluation(state: TestState) -> str:
    if state["quality_pass"]:
        return "human_review"
    if state.get("attempts", 0) >= MAX_ATTEMPTS:
        return "rejected"
    return "generate_test_cases"


def route_after_review(state: TestState) -> str:
    decision = state["decision"].strip().lower()

    if decision == "approve":
        return "approved"
    if decision == "edit":
        if state.get("attempts", 0) >= MAX_ATTEMPTS:
            return "rejected"
        return "edit"
    if decision in {"approved", "rejected"}:
        return decision
    if decision == "reject":
        return "rejected"

    raise ValueError(f"Unsupported review decision: {decision}")


route = route_after_review
