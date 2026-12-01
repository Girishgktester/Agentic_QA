from langgraph.graph import StateGraph, START, END

from graph.state import Agent2State

from nodes.input_loader import load_test_cases
from nodes.page_reader import read_page
from nodes.code_generator import generate_autopmated_tests
from nodes.code_saver import save_test_automated_tests
from nodes.automation_executor import run_test
from nodes.code_fixer import fix_test
from nodes.human_review import human_review

from graph.routing import route_human_review, route_input, route_test_result


def build_graph(checkpointer=None):

    builder = StateGraph(Agent2State)

    # Register nodes
    builder.add_node("load_test_cases", load_test_cases)
    builder.add_node("read_page", read_page)
    builder.add_node("generate_autopmated_tests", generate_autopmated_tests)
    builder.add_node("save_test_automated_tests", save_test_automated_tests)
    builder.add_node("run_test", run_test)
    builder.add_node("fix_test", fix_test)
    builder.add_node("human_review", human_review)

    # Define workflow
    builder.add_edge(START, "load_test_cases")
    builder.add_conditional_edges(
        "load_test_cases",
        route_input,
        {
            "continue": "read_page",
            "failed": END,
        },
    )
    builder.add_edge("read_page", "generate_autopmated_tests")
    builder.add_edge("generate_autopmated_tests", "save_test_automated_tests")
    builder.add_edge("save_test_automated_tests", "run_test")

    # Conditional routing
    builder.add_conditional_edges(
        "run_test",
        route_test_result,
        {
            "finished": "human_review",
            "fix": "fix_test",
        },
    )

    # Retry workflow
    builder.add_edge("fix_test", "save_test_automated_tests")

    # Human review
    builder.add_conditional_edges(
        "human_review",
        route_human_review,
        {
            "finished": END,
            "edit": "fix_test",
        },
    )

    return builder.compile(checkpointer=checkpointer)