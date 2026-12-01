from typing import Literal

from graph.state import Agent2State


def route_test_result(state: Agent2State) -> Literal["finished", "fix"]:
    if state["passed"] or state["automation_attempts"] >= 3:
        return "finished"
    return "fix"