import json

from pydantic import ValidationError

from ..graph.state import Agent2State
from ..schemas.test_case import TestCases


def load_test_cases(state: Agent2State) -> Agent2State:

    input_file = state["input_file"]

    try:
        with open(input_file, "r", encoding="utf-8") as file:
            raw_data = json.load(file)

        validated_data = TestCases.model_validate(raw_data)

        return {
            "test_cases": validated_data.test_cases,
            "status": "success",
            "error": ""
        }

    except FileNotFoundError:
        return {
            "status": "failed",
            "error": f"Input file not found: {input_file}"
        }

    except json.JSONDecodeError as error:
        return {
            "status": "failed",
            "error": f"Invalid JSON: {error}"
        }

    except ValidationError as error:
        return {
            "status": "failed",
            "error": f"Invalid test case schema: {error}"
        }