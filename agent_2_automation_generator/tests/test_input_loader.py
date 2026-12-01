import json

from agent_2_automation_generator.nodes.input_loader import load_test_cases


def test_load_valid_test_cases(tmp_path):

    test_file = tmp_path / "testcases.json"

    data = {
        "test_cases": [
            {
                "test_case_id": "TC_LOGIN_001",
                "title": "Verify successful login",
                "test_data": {
                    "username": "testuser",
                    "password": "password123"
                },
                "steps": [
                    "Open login page",
                    "Enter username",
                    "Enter password",
                    "Click login"
                ],
                "expected_result": "User should be logged in",
                "actual_result": ""
            }
        ]
    }

    test_file.write_text(json.dumps(data))

    result = load_test_cases({
        "input_file": str(test_file)
    })

    assert result["status"] == "success"
    assert len(result["test_cases"]) == 1
    assert result["test_cases"][0].test_case_id == "TC_LOGIN_001"


def test_missing_input_file():

    result = load_test_cases({
        "input_file": "missing.json"
    })

    assert result["status"] == "failed"
    assert "not found" in result["error"]


def test_invalid_json(tmp_path):

    test_file = tmp_path / "invalid.json"
    test_file.write_text("{invalid json}")

    result = load_test_cases({
        "input_file": str(test_file)
    })

    assert result["status"] == "failed"
    assert "Invalid JSON" in result["error"]


def test_invalid_test_case_schema(tmp_path):

    test_file = tmp_path / "invalid_schema.json"

    data = {
        "test_cases": [
            {
                "test_case_id": "TC001",
                "title": "Login test"
            }
        ]
    }

    test_file.write_text(json.dumps(data))

    result = load_test_cases({
        "input_file": str(test_file)
    })

    assert result["status"] == "failed"
    assert "schema" in result["error"]