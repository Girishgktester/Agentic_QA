from unittest.mock import patch

from graph.builder import build_graph
from langgraph.checkpoint.memory import MemorySaver
from langgraph.types import Command


def test_successful_run_routes_to_human_review():

    config = {
        "configurable": {
            "thread_id": "test-success-001"
        }
    }

    initial_state = {
        "input_file": "dummy.json",
        "app_url": "http://localhost:3000",
        "playwright_project_path": ".",
        "automation_attempts": 0,
    }

    with patch("graph.builder.load_test_cases") as load_mock, \
         patch("graph.builder.read_page") as page_mock, \
         patch("graph.builder.generate_autopmated_tests") as generate_mock, \
         patch("graph.builder.save_test_automated_tests") as save_mock, \
         patch("graph.builder.run_test") as run_mock:

        graph = build_graph(checkpointer=MemorySaver())
        load_mock.return_value = {"test_cases": [], "status": "success"}
        page_mock.return_value = {"page_snapshot": "Login page"}
        generate_mock.return_value = {"test_code": "test code"}
        save_mock.return_value = {}
        run_mock.return_value = {
            "passed": True,
            "run_result": "1 test passed",
        }

        # First invocation pauses at human_review
        interrupted_result = graph.invoke(initial_state, config=config)

        # Resume human review
        result = graph.invoke(
            Command(resume={
                "decision": "approve",
                "feedback": ""
            }),
            config=config
        )

        assert result["decision"] == "approve"


def test_edit_review_revises_and_reruns_test():
    config = {"configurable": {"thread_id": "test-edit-001"}}
    initial_state = {
        "input_file": "dummy.json",
        "app_url": "http://localhost:3000",
        "playwright_project_path": ".",
        "automation_attempts": 0,
    }

    with patch("graph.builder.load_test_cases") as load_mock, \
         patch("graph.builder.read_page") as page_mock, \
         patch("graph.builder.generate_autopmated_tests") as generate_mock, \
         patch("graph.builder.save_test_automated_tests") as save_mock, \
         patch("graph.builder.run_test") as run_mock, \
         patch("graph.builder.fix_test") as fix_mock:
        graph = build_graph(checkpointer=MemorySaver())
        load_mock.return_value = {"test_cases": [], "status": "success"}
        page_mock.return_value = {"page_snapshot": "Login page"}
        generate_mock.return_value = {"test_code": "initial test"}
        save_mock.return_value = {}
        run_mock.side_effect = [
            {"passed": True, "run_result": "1 test passed"},
            {"passed": True, "run_result": "1 test passed after edits"},
            {"passed": True, "run_result": "1 test passed after second edit"},
        ]
        fix_mock.side_effect = [
            {"test_code": "revised test", "automation_attempts": 3},
            {"test_code": "revised test again", "automation_attempts": 4},
        ]

        graph.invoke(initial_state, config=config)
        result = graph.invoke(
            Command(resume={"decision": "edit", "feedback": "Update the assertion"}),
            config=config,
        )

        assert fix_mock.called
        assert run_mock.call_count == 2
        assert result["test_code"] == "revised test"
        assert graph.get_state(config).next

        result = graph.invoke(
            Command(resume={"decision": "edit", "feedback": "Add the requested wait"}),
            config=config,
        )
        assert fix_mock.call_count == 2
        assert run_mock.call_count == 3
        assert result["test_code"] == "revised test again"
        assert graph.get_state(config).next

        result = graph.invoke(
            Command(resume={"decision": "approve", "feedback": ""}),
            config=config,
        )
        assert result["decision"] == "approve"


def test_failed_input_loading_stops_before_reading_page():
    initial_state = {
        "input_file": "missing.json",
        "app_url": "http://localhost:3000",
        "playwright_project_path": ".",
        "automation_attempts": 0,
    }

    with patch("graph.builder.load_test_cases") as load_mock, \
         patch("graph.builder.read_page") as page_mock:
        graph = build_graph()
        load_mock.return_value = {
            "status": "failed",
            "error": "Input file not found: missing.json",
        }

        result = graph.invoke(initial_state)

        assert result["status"] == "failed"
        assert result["error"] == "Input file not found: missing.json"
        page_mock.assert_not_called()
