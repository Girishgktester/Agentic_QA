from agent_2_automation_generator.graph.routing import route_test_result


def test_route_to_finished_when_test_passes():
    state = {
        "passed": True,
        "automation_attempts": 1,
    }

    assert route_test_result(state) == "finished"


def test_route_to_fix_when_test_fails_and_attempts_below_limit():
    state = {
        "passed": False,
        "automation_attempts": 1,
    }

    assert route_test_result(state) == "fix"


def test_route_to_finished_when_max_attempts_reached():
    state = {
        "passed": False,
        "automation_attempts": 3,
    }

    assert route_test_result(state) == "finished"