import json

from langgraph.types import Command

from agent_1_testcase_generator.graph.workflow import build_graph
from agent_1_testcase_generator.nodes.save import save_test_cases
from agent_1_testcase_generator.tests.fakes.workflow_nodes import (
    WorkflowNodeRecorder,
)


def build_test_workflow(monkeypatch):
    recorder = WorkflowNodeRecorder(save_test_cases)

    for node_name in (
        "load_document",
        "analyze_requirements",
        "generate_test_cases",
        "validate_test_cases",
    ):
        monkeypatch.setattr(
            f"agent_1_testcase_generator.graph.workflow.{node_name}",
            getattr(recorder, node_name),
        )

    monkeypatch.setattr(
        "agent_1_testcase_generator.graph.workflow.save_test_cases",
        recorder.save_test_cases,
    )

    return build_graph(), recorder


class TestWorkflowDecisions:
    def test_approve_workflow_saves_test_cases(self, monkeypatch, tmp_path):
        graph, recorder = build_test_workflow(monkeypatch)
        output_file = tmp_path / "approved_test_cases.json"
        config = {"configurable": {"thread_id": "approve-workflow"}}

        paused = graph.invoke(
            {
                "input_file": str(tmp_path / "requirements.txt"),
                "output_file": str(output_file),
            },
            config=config,
        )

        assert "__interrupt__" in paused
        assert recorder.calls == [
            "load_document",
            "analyze_requirements",
            "generate_test_cases",
            "validate_test_cases",
        ]

        result = graph.invoke(
            Command(resume={"decision": "approved", "feedback": ""}),
            config=config,
        )

        assert recorder.calls == [
            "load_document",
            "analyze_requirements",
            "generate_test_cases",
            "validate_test_cases",
            "save_test_cases",
        ]
        assert "__interrupt__" not in result
        assert result["decision"] == "approved"
        assert result["output_file"] == str(output_file)
        assert json.loads(output_file.read_text(encoding="utf-8")) == {
            "test_cases": [{"test_case_id": "TC001"}],
        }

    def test_reject_workflow_terminates_without_saving(
        self,
        monkeypatch,
        tmp_path,
    ):
        graph, recorder = build_test_workflow(monkeypatch)
        output_file = tmp_path / "rejected_test_cases.json"
        config = {"configurable": {"thread_id": "reject-workflow"}}

        graph.invoke(
            {
                "input_file": str(tmp_path / "requirements.txt"),
                "output_file": str(output_file),
            },
            config=config,
        )
        result = graph.invoke(
            Command(resume={"decision": "rejected", "feedback": ""}),
            config=config,
        )

        assert recorder.calls == [
            "load_document",
            "analyze_requirements",
            "generate_test_cases",
            "validate_test_cases",
        ]
        assert "__interrupt__" not in result
        assert not output_file.exists()

    def test_edit_workflow_regenerates_with_feedback(
        self,
        monkeypatch,
        tmp_path,
    ):
        graph, recorder = build_test_workflow(monkeypatch)
        output_file = tmp_path / "edited_test_cases.json"
        config = {"configurable": {"thread_id": "edit-workflow"}}
        input_state = {
            "input_file": str(tmp_path / "requirements.txt"),
            "output_file": str(output_file),
        }

        graph.invoke(input_state, config=config)
        graph.invoke(
            Command(
                resume={
                    "decision": "edit",
                    "feedback": "Add invalid login coverage",
                }
            ),
            config=config,
        )
        result = graph.invoke(
            Command(resume={"decision": "rejected", "feedback": ""}),
            config=config,
        )

        assert recorder.calls == [
            "load_document",
            "analyze_requirements",
            "generate_test_cases",
            "validate_test_cases",
            "generate_test_cases",
            "validate_test_cases",
        ]
        assert recorder.feedbacks == ["", "Add invalid login coverage"]
        assert result["decision"] == "rejected"
        assert not output_file.exists()

    def test_checkpoint_waits_for_review(self, monkeypatch, tmp_path):
        graph, recorder = build_test_workflow(monkeypatch)
        config = {"configurable": {"thread_id": "checkpoint-workflow"}}

        paused = graph.invoke(
            {
                "input_file": str(tmp_path / "requirements.txt"),
                "output_file": str(tmp_path / "test_cases.json"),
            },
            config=config,
        )

        assert "__interrupt__" in paused
        assert recorder.calls[-1] == "validate_test_cases"

        result = graph.invoke(
            Command(resume={"decision": "rejected", "feedback": ""}),
            config=config,
        )

        assert "__interrupt__" not in result
        assert result["decision"] == "rejected"
