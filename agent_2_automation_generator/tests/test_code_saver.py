from agent_2_automation_generator.nodes.code_saver import save_test_automated_tests


def test_save_test_automated_tests(tmp_path):

    output_file = tmp_path / "generated_automated" / "test_login.spec.ts"

    state = {
        "automated_output_file": str(output_file),
        "test_code": """
import { test, expect } from '@playwright/test';

test('Verify login page', async ({ page }) => {
    await page.goto('https://example.com');
});
"""
    }

    result = save_test_automated_tests(state)

    assert result == {}
    assert output_file.exists()

    saved_code = output_file.read_text(encoding="utf-8")

    assert "import { test, expect }" in saved_code
    assert "Verify login page" in saved_code