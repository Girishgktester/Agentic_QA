import sys
from pathlib import Path

if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from deepeval import evaluate
from deepeval.evaluate import AsyncConfig, DisplayConfig
from deepeval.metrics import AnswerRelevancyMetric, FaithfulnessMetric, GEval
from deepeval.test_case import LLMTestCase, SingleTurnParams

from agent_1_testcase_generator.config.settings import (
    CONFIDENT_AI_OFFICIAL,
    MODEL_NAME,
)
from agent_1_testcase_generator.graph.state import TestState


QUALITY_CRITERIA = (
    "The generated manual test case must cover every acceptance criterion in the "
    "requirement, use atomic and executable steps, and define an expected result "
    "that is specific and verifiable. Do not reward requirements or behavior that "
    "are not present in the original requirement."
)


def validate_test_cases(state: TestState) -> dict:
    test_case = LLMTestCase(
        input=state["user_story"],
        actual_output=state["test_cases"],
        retrieval_context=[state["user_story"]],
    )

    relevancy = AnswerRelevancyMetric(
        threshold=0.7, model=MODEL_NAME, include_reason=True
    )
    faithfulness = FaithfulnessMetric(
        threshold=0.7, model=MODEL_NAME, include_reason=True
    )
    quality = GEval(
        name="Test Case Quality",
        evaluation_params=[SingleTurnParams.INPUT, SingleTurnParams.ACTUAL_OUTPUT],
        criteria=QUALITY_CRITERIA,
        threshold=0.7,
        model=MODEL_NAME,
        async_mode=False,
    )

    if CONFIDENT_AI_OFFICIAL:
        result = evaluate(
            test_cases=[test_case],
            metrics=[relevancy, faithfulness, quality],
            identifier="agent-1-test-case-generation",
            official=True,
            async_config=AsyncConfig(run_async=False),
            display_config=DisplayConfig(
                show_indicator=False,
                print_results=False,
                inspect_after_run=False,
            ),
        )
        metric_results = result.test_results[0].metrics_data
        relevancy_result, faithfulness_result, quality_result = metric_results
    else:
        relevancy.measure(test_case)
        faithfulness.measure(test_case)
        quality.measure(test_case)
        relevancy_result = relevancy
        faithfulness_result = faithfulness
        quality_result = quality

    print("\nDeepEval validation results:")
    for metric_name, metric_result in (
        ("Answer Relevancy", relevancy_result),
        ("Faithfulness", faithfulness_result),
        ("Test Case Quality", quality_result),
    ):
        status = "PASS" if metric_result.success else "FAIL"
        print(
            f"{metric_name} using {MODEL_NAME}: "
            f"score={metric_result.score:.3f}, status={status}"
        )
        print(f"Reason: {metric_result.reason}")

    return {
        "relevancy_score": relevancy_result.score,
        "relevancy_reason": relevancy_result.reason,
        "relevancy_pass": relevancy_result.success,
        "faithfulness_score": faithfulness_result.score,
        "faithfulness_reason": faithfulness_result.reason,
        "faithfulness_pass": faithfulness_result.success,
        "quality_score": quality_result.score,
        "quality_reason": quality_result.reason,
        "quality_pass": quality_result.success,
    }
