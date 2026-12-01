from typing import Literal

from graph.state import Agent2State


def route_input(state: Agent2State) -> Literal["continue", "failed"]:
    if state["status"] == "success":
        return "continue"
    return "failed"


def route_test_result(state: Agent2State) -> Literal["finished", "fix"]:
    if state["passed"] or state["automation_attempts"] >= 3:
        return "finished"
    return "fix"


def route_human_review(state: Agent2State) -> Literal["finished", "edit"]:
    if state["decision"] == "edit":
        return "edit"
    return "finished"
