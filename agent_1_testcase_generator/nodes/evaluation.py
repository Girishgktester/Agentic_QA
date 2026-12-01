from deepeval.metrics import AnswerRelevancyMetric, FaithfulnessMetric, GEval
from deepeval.test_case import LLMTestCase, SingleTurnParams

from ..config.settings import MODEL_NAME
from ..graph.state import TestState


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

    relevancy.measure(test_case)
    faithfulness.measure(test_case)
    quality.measure(test_case)

    return {
        "relevancy_score": relevancy.score,
        "relevancy_reason": relevancy.reason,
        "relevancy_pass": relevancy.success,
        "faithfulness_score": faithfulness.score,
        "faithfulness_reason": faithfulness.reason,
        "faithfulness_pass": faithfulness.success,
        "quality_score": quality.score,
        "quality_reason": quality.reason,
        "quality_pass": quality.success,
    }
