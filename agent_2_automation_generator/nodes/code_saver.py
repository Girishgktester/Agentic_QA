from pathlib import Path

from ..graph.state import Agent2State


def save_test_automated_tests(state: Agent2State) -> Agent2State:
    output_file = Path(state["automated_output_file"])
    print(f"Saving test to {output_file}")
    output_file.parent.mkdir(parents=True, exist_ok=True)
    output_file.write_text(state["test_code"], encoding="utf-8")
    return {}