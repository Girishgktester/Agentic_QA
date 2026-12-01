import re
from typing import Dict, List

from ..graph.state import TestState
from ..schemas.test_case import TestCases


CRITERION_PATTERN = re.compile(r"^\s*(\d+)[.)]\s+(.+?)\s*$")
HEADING_PATTERN = re.compile(r"^\s*(?:#{1,6}\s+|\*\*[^*]+\*\*:)" )


def extract_acceptance_criteria(user_story: str) -> Dict[str, str]:
    criteria: Dict[str, str] = {}
    in_acceptance_section = False

    for line in user_story.splitlines():
        stripped = line.strip()
        lowered = stripped.lower()

        if "acceptance criteria" in lowered:
            in_acceptance_section = True
            continue

        if in_acceptance_section and stripped and HEADING_PATTERN.match(stripped):
            break

        if in_acceptance_section:
            match = CRITERION_PATTERN.match(line)
            if match:
                criteria[f"AC{match.group(1)}"] = match.group(2)

    return criteria


def trace_test_cases(state: TestState) -> dict:
    criteria = extract_acceptance_criteria(state["user_story"])
    test_cases = TestCases.model_validate_json(state["test_cases"])
    criterion_ids = set(criteria)

    coverage: Dict[str, List[str]] = {
        criterion_id: [] for criterion_id in criteria
    }
    unknown_criteria = set()

    for test_case in test_cases.test_cases:
        for criterion_id in test_case.covered_criteria:
            if criterion_id in criterion_ids:
                coverage[criterion_id].append(test_case.test_case_id)
            else:
                unknown_criteria.add(criterion_id)

    uncovered_criteria = [
        criterion_id for criterion_id, case_ids in coverage.items() if not case_ids
    ]
    traceability_pass = not uncovered_criteria and not unknown_criteria

    if not criteria:
        reason = "No numbered acceptance criteria were found."
    elif traceability_pass:
        reason = "Every acceptance criterion is covered by at least one test case."
    else:
        missing = ", ".join(uncovered_criteria) or "none"
        unknown = ", ".join(sorted(unknown_criteria)) or "none"
        reason = f"Uncovered criteria: {missing}. Unknown criteria IDs: {unknown}."

    return {
        "acceptance_criteria": criteria,
        "criterion_coverage": coverage,
        "uncovered_criteria": uncovered_criteria,
        "traceability_pass": traceability_pass,
        "traceability_reason": reason,
    }
