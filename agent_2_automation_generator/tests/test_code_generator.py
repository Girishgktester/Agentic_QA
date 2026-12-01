from types import SimpleNamespace
from unittest.mock import Mock

from nodes import code_generator
from nodes.code_generator import generate_autopmated_tests


def test_generate_automated_tests_uses_configured_llm(monkeypatch):
    test_case = Mock()
    test_case.model_dump_json.return_value = '{"test_case_id":"TC001"}'
    llm = Mock()
    llm.invoke.return_value.content = "```typescript\nconst result = true;\n```"
    monkeypatch.setattr("nodes.code_generator.get_llm", lambda: llm)
    monkeypatch.setattr(
        code_generator,
        "evaluate_generated_code",
        lambda *args: {"automation_quality": {"score": 0.9}},
    )

    result = generate_autopmated_tests(
        {
            "app_url": "https://example.test/login",
            "page_snapshot": "- textbox 'Username'",
            "test_cases": [test_case],
        }
    )

    assert result == {
        "test_code": "const result = true;",
        "automation_attempts": 1,
        "deepeval_results": {"automation_quality": {"score": 0.9}},
    }
    llm.invoke.assert_called_once()
    assert "https://example.test/login" in llm.invoke.call_args.args[0]
    assert "TC001" in llm.invoke.call_args.args[0]


def test_generated_code_evaluates_all_metrics(monkeypatch, capsys):
    test_case = Mock()
    test_case.model_dump_json.return_value = '{"test_case_id":"TC001"}'
    llm = Mock()
    llm.invoke.return_value.content = "test('login', async () => {});"
    monkeypatch.setattr(code_generator, "get_llm", lambda: llm)

    metric_specs = [
        ("AnswerRelevancyMetric", "answer_relevancy"),
        ("FaithfulnessMetric", "faithfulness"),
        ("HallucinationMetric", "hallucination"),
        ("GEval", "automation_quality"),
    ]
    metrics = {}
    for index, (metric_name, result_name) in enumerate(metric_specs):
        metric = SimpleNamespace(
            score=0.8 + index * 0.01,
            reason=f"{result_name} reason",
            success=True,
            measure=Mock(),
        )
        metrics[result_name] = metric
        monkeypatch.setattr(
            code_generator,
            metric_name,
            Mock(return_value=metric),
        )

    result = code_generator.generate_autopmated_tests(
        {
            "app_url": "https://example.test/login",
            "page_snapshot": "button 'Sign in'",
            "test_cases": [test_case],
        }
    )

    assert set(result["deepeval_results"]) == set(metrics)
    for name, metric in metrics.items():
        assert result["deepeval_results"][name] == {
            "score": metric.score,
            "reason": metric.reason,
            "passed": True,
        }
        metric.measure.assert_called_once()
    output = capsys.readouterr().out
    for name in metrics:
        assert f"DeepEval {name}" in output


def test_deepeval_error_does_not_block_generation(monkeypatch):
    test_case = Mock()
    test_case.model_dump_json.return_value = '{"test_case_id":"TC001"}'
    llm = Mock()
    llm.invoke.return_value.content = "```ts\nconst generated = true;\n```"
    monkeypatch.setattr(code_generator, "get_llm", lambda: llm)
    monkeypatch.setattr(
        code_generator,
        "evaluate_generated_code",
        Mock(side_effect=RuntimeError("model unavailable")),
    )

    result = code_generator.generate_autopmated_tests(
        {
            "app_url": "https://example.test/login",
            "page_snapshot": "Login page",
            "test_cases": [test_case],
        }
    )

    assert result == {
        "test_code": "const generated = true;",
        "automation_attempts": 1,
        "deepeval_error": "model unavailable",
    }
