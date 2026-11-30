import pytest

from agent_1_testcase_generator.graph.workflow import build_graph


class TestAgentWorkflow:
    def test_graph_compiles_and_registers_nodes(self):
        graph = build_graph()

        assert graph is not None

        graph_nodes = graph.get_graph().nodes

        expected_nodes = {
            "load_document",
            "analyze_requirements",
            "generate_test_cases",
            "validate_test_cases",
            "human_review",
            "save_test_cases",
        }

        assert expected_nodes.issubset(set(graph_nodes.keys()))

    def test_graph_has_correct_normal_edges(self):
        graph = build_graph()

        edges = graph.get_graph().edges

        actual_edges = {
            (edge.source, edge.target)
            for edge in edges
        }

        expected_edges = {
            ("__start__", "load_document"),
            ("load_document", "analyze_requirements"),
            ("analyze_requirements", "generate_test_cases"),
            ("generate_test_cases", "validate_test_cases"),
            ("validate_test_cases", "human_review"),
            ("save_test_cases", "__end__"),
        }

        assert expected_edges.issubset(actual_edges)

    @pytest.mark.parametrize(
        ("decision", "expected_destination"),
        [
            ("approved", "save_test_cases"),
            ("rejected", "__end__"),
            ("edit", "generate_test_cases"),
        ],
    )
    def test_graph_has_correct_conditional_routing(
        self,
        decision,
        expected_destination,
    ):
        graph = build_graph()

        conditional_edges = {
            (edge.data, edge.target)
            for edge in graph.get_graph().edges
            if edge.source == "human_review" and edge.conditional
        }

        assert (decision, expected_destination) in conditional_edges
