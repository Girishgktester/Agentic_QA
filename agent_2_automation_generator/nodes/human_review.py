
from langgraph.types import interrupt
from graph.state import Agent2State


def human_review(state: Agent2State) -> dict:

    response = interrupt({
        "message": "Review the generated Playwright automation",
        "test_code": state.get("test_code", ""),
        "run_result": state.get("run_result", ""),
        "passed": state.get("passed", False),
    })

    decision = response["decision"].strip().lower()

    return {
        "decision": decision,
        "feedback": response.get("feedback", "").strip(),
    }
