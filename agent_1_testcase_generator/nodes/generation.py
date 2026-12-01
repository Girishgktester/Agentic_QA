from ..config.settings import MAX_ATTEMPTS, get_llm
from ..graph.state import TestState
from ..schemas.test_case import TestCases


def generate_test_cases(state: TestState) -> dict:
    current_attempts = state.get("attempts", 0)
    if current_attempts >= MAX_ATTEMPTS:
        raise RuntimeError(
            f"Maximum generation attempts ({MAX_ATTEMPTS}) reached"
        )

    feedback = state.get("feedback", "").strip()
    quality_reason = state.get("quality_reason", "").strip()
    traceability_reason = state.get("traceability_reason", "").strip()
    instruction = (
        "Generate test cases covering every acceptance criterion. Each test case "
        "must list the criterion IDs it covers in covered_criteria."
    )

    if traceability_reason and not state.get("traceability_pass", True):
        instruction = (
            "Regenerate test cases to cover every acceptance criterion. Address "
            "this traceability feedback:\n"
            f"{traceability_reason}"
        )
    elif quality_reason and not state.get("quality_pass", True):
        instruction = (
            "Regenerate the test case to address this quality evaluation feedback:\n"
            f"{quality_reason}"
        )
    elif feedback:
        instruction = (
            f"Regenerate the test case using this reviewer feedback:\n{feedback}"
        )

    prompt = f"""
             Generate manual test cases from the requirement analysis below.
            {instruction}
            Do not invent requirements. Leave actual_result blank.
            Return valid data matching the requested schema.
            Use criterion IDs AC1, AC2, and so on for covered_criteria.

            Requirement analysis:
            {state["analysis"]}
    """
    response = get_llm().with_structured_output(
        TestCases, method="function_calling"
    ).invoke(prompt)
    test_cases_json = response.model_dump_json(indent=2)
    validated_test_cases = TestCases.model_validate_json(test_cases_json)
    test_cases_json = validated_test_cases.model_dump_json(indent=2)
    attempts = current_attempts + 1

    print(
        f"\nGenerated test cases (attempt {attempts}/{MAX_ATTEMPTS}):\n"
        f"{test_cases_json}"
    )

    return {"test_cases": test_cases_json, "attempts": attempts}
