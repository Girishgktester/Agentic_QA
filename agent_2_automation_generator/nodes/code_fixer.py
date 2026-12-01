
from graph.state import Agent2State
from nodes.code_generator import clean_code
from config.settings import get_llm

def fix_test(state: Agent2State) -> Agent2State:
    if state.get("feedback"):
        print("Asking AI to revise the test using your review feedback...")
    else:
        print("Asking AI to fix the failed test using Playwright output...")

    test_cases = "\n".join(
        test_case.model_dump_json(indent=2)
        for test_case in state["test_cases"]
    )

    prompt = f"""
The Playwright test below failed and needs to be corrected.
Use the review feedback, error message, and page snapshots to revise the test.
Use the exact accessible names shown in the latest page snapshot for locators.
Preserve the manual test's intent, but do not preserve a locator that does not match the page.
For example, if the snapshot shows a button named Submit and the test looks for Login,
change the locator to Submit.
Return ONLY the full revised TypeScript code. No explanation, no markdown.

Reviewer feedback:
{state.get('feedback', '')}

Manual test case:
{test_cases}

Page snapshot of the starting page (real elements on the page):
{state['page_snapshot']}

Test code:
{state['test_code']}

Playwright output from the previous run:
{state['run_result']}
"""

    response = get_llm().invoke(prompt)

    return {
        "test_code": clean_code(response.content),
        "automation_attempts": state["automation_attempts"] + 1,
    }