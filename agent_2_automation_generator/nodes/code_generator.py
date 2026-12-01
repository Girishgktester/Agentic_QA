from config.settings import get_llm
from graph.state import Agent2State

def clean_code(text: str):
    for fence in ["```typescript", "```ts", "```"]:
        text = text.replace(fence, "")
    return text.strip()


def generate_autopmated_tests(state: Agent2State) -> Agent2State:
    print("Generating Playwright test using AI...")

    test_cases_json = "\n".join(
        test_case.model_dump_json(indent=2)
        for test_case in state["test_cases"]
    )

    prompt = f"""
You are a QE automation engineer.
Convert the manual test case below into a Playwright test in TypeScript.

Rules:
- Use Playwright Test: import {{ test, expect }} from '@playwright/test';
- Write one test() for the whole test case, using the `page` fixture.
- Start the test with `await page.goto('{state['app_url']}');`.
- Use await expect() for every verification step.
- Use locators like getByRole() and getByPlaceholder() based on the page snapshot below.
- Only use elements and accessible names that exist in the page snapshot. Do not guess.
- Preserve the test case's intent, but match locators to the actual page elements,
  even when the page uses a different label than the manual test case.
- Return ONLY TypeScript code. No explanation, no markdown.

Manual test case:
{test_cases_json}

Page snapshot of the starting page (real elements on the page):
{state['page_snapshot']}
"""

    response = get_llm().invoke(prompt)

    return {
        "test_code": clean_code(response.content),
        "automation_attempts": 1,
    }