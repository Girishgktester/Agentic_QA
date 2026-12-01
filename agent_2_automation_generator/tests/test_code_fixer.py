from unittest.mock import MagicMock

from agent_2_automation_generator.nodes import code_fixer


def test_fix_test(monkeypatch):
    fake_llm = MagicMock()
    fake_llm.invoke.return_value.content = (
        "```typescript\n"
        "import { test, expect } from '@playwright/test';\n"
        "test('fixed test', async ({ page }) => {});\n"
        "```"
    )

    monkeypatch.setattr(code_fixer, "get_llm", lambda: fake_llm)

    state = {
        "test_cases": [
            MagicMock(
                model_dump_json=lambda indent: '{"test_case_id": "TC001"}'
            )
        ],
        "page_snapshot": "Page title: Login",
        "test_code": "old test code",
        "run_result": "Locator not found",
        "automation_attempts": 1,
    }

    result = code_fixer.fix_test(state)

    assert "test('fixed test'" in result["test_code"]
    assert "```" not in result["test_code"]
    assert result["automation_attempts"] == 2

    prompt = fake_llm.invoke.call_args[0][0]

    assert "TC001" in prompt
    assert "Page title: Login" in prompt
    assert "old test code" in prompt
    assert "Locator not found" in prompt