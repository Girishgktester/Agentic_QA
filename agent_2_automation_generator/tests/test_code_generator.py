from unittest.mock import Mock

from agent_2_automation_generator.nodes.code_generator import (
    generate_autopmated_tests,
)


def test_generate_automated_tests_uses_configured_llm(monkeypatch):
    test_case = Mock()
    test_case.model_dump_json.return_value = '{"test_case_id":"TC001"}'
    llm = Mock()
    llm.invoke.return_value.content = "```typescript\nconst result = true;\n```"
    monkeypatch.setattr(
        "agent_2_automation_generator.nodes.code_generator.get_llm",
        lambda: llm,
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
    }
    llm.invoke.assert_called_once()
    assert "https://example.test/login" in llm.invoke.call_args.args[0]
    assert "TC001" in llm.invoke.call_args.args[0]