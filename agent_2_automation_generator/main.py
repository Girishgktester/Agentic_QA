
from pathlib import Path
from graph.builder import build_graph
from langgraph.checkpoint.memory import MemorySaver
from langgraph.types import Command

def main():
    repo_root = Path(__file__).resolve().parents[1]
    playwright_project = Path(__file__).resolve().parent / "playwright-project"

    graph = build_graph(checkpointer=MemorySaver())
    config = {"configurable": {"thread_id": "playwright-automation-review"}}

    initial_state = {
        "input_file": str(repo_root / "agent_1_testcase_generator" / "output" / "test_cases.json"),
        "app_url": "https://practicetestautomation.com/practice-test-login/",
        "playwright_project_path": str(playwright_project),
        "automated_output_file": str(playwright_project / "tests" / "generated.spec.ts"),
        "automation_attempts": 0,
    }
    graph.invoke(initial_state, config=config)
    while graph.get_state(config).next:
        decision = input("Enter approve, edit, or reject: ").strip().lower()
        while decision not in {"approve", "edit", "reject"}:
            decision = input("Please enter approve, edit, or reject: ").strip().lower()

        feedback = input("Enter requested changes: ").strip() if decision == "edit" else ""
        graph.invoke(
            Command(resume={"decision": decision, "feedback": feedback}),
            config=config,
        )


if __name__ == "__main__":
    main()
