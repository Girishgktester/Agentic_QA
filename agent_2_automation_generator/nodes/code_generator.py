from deepeval.metrics import (
    AnswerRelevancyMetric,
    FaithfulnessMetric,
    GEval,
    HallucinationMetric,
)
from deepeval.test_case import LLMTestCase, SingleTurnParams

from config.settings import MODEL_NAME, get_llm
from graph.state import Agent2State


AUTOMATION_QUALITY_CRITERIA = (
    "The generated Playwright test must preserve the manual test case's intent, "
    "cover its relevant steps, use locators grounded in the supplied page snapshot, "
    "and assert the expected result. Do not reward unsupported actions, controls, "
    "or behavior."
)


def evaluate_generated_code(
    test_cases_json: str,
    page_snapshot: str,
    test_code: str,
) -> dict:
    context = [test_cases_json, page_snapshot]
    test_case = LLMTestCase(
        input=test_cases_json,
        actual_output=test_code,
        context=context,
        retrieval_context=context,
    )
    metrics = {
        "answer_relevancy": AnswerRelevancyMetric(
            threshold=0.7, model=MODEL_NAME, include_reason=True
        ),
        "faithfulness": FaithfulnessMetric(
            threshold=0.7, model=MODEL_NAME, include_reason=True
        ),
        "hallucination": HallucinationMetric(
            threshold=0.7, model=MODEL_NAME, include_reason=True
        ),
        "automation_quality": GEval(
            name="Automation Quality",
            evaluation_params=[
                SingleTurnParams.INPUT,
                SingleTurnParams.ACTUAL_OUTPUT,
                SingleTurnParams.CONTEXT,
            ],
            criteria=AUTOMATION_QUALITY_CRITERIA,
            threshold=0.7,
            model=MODEL_NAME,
            async_mode=False,
        ),
    }
    results = {}

    for name, metric in metrics.items():
        metric.measure(test_case)
        results[name] = {
            "score": metric.score,
            "reason": metric.reason,
            "passed": metric.success,
        }
        print(
            f"DeepEval {name} | model={MODEL_NAME} | score={metric.score} | "
            f"passed={metric.success} | reason={metric.reason}"
        )

    return results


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
    test_code = clean_code(response.content)
    result = {
        "test_code": test_code,
        "automation_attempts": 1,
    }

    try:
        result["deepeval_results"] = evaluate_generated_code(
            test_cases_json,
            state["page_snapshot"],
            test_code,
        )
    except Exception as error:
        result["deepeval_error"] = str(error)
        print(f"DeepEval evaluation unavailable: {error}")

    return result
