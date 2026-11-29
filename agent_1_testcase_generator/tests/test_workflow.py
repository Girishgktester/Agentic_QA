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
