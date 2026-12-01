
from ..graph.state import Agent2State
from ..nodes.code_generator import clean_code
from ..config.settings import get_llm

def fix_test(state: Agent2State) -> Agent2State:
    print("Asking AI to fix the test using the error message...")

    test_cases = "\n".join(
        test_case.model_dump_json(indent=2)
        for test_case in state["test_cases"]
    )

    prompt = f"""
The Playwright test below failed. Fix it.
The error message contains a snapshot of the real page at the moment it failed.
Use it, and the starting page snapshot below, to correct locators and expected values.
Only use elements that exist in a snapshot. Do not guess.
If an element named in the test case does not exist in a snapshot,
do not replace it. Keep the exact name from the test case so the test keeps failing.
Return ONLY the full fixed TypeScript code. No explanation, no markdown.

Manual test case:
{test_cases}

Page snapshot of the starting page (real elements on the page):
{state['page_snapshot']}

Test code:
{state['test_code']}

Error message:
{state['run_result']}
"""

    response = get_llm().invoke(prompt)

    return {
        "test_code": clean_code(response.content),
        "automation_attempts": state["automation_attempts"] + 1,
    }