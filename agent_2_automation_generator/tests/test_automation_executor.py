from unittest.mock import MagicMock

from agent_2_automation_generator.nodes.automation_executor import run_test


def test_run_test_passed(monkeypatch, tmp_path):

    mock_result = MagicMock()
    mock_result.returncode = 0
    mock_result.stdout = "1 passed"
    mock_result.stderr = ""

    mock_subprocess = MagicMock()
    mock_subprocess.run.return_value = mock_result

    monkeypatch.setattr(
        "agent_2_automation_generator.nodes.automation_executor.subprocess",
        mock_subprocess
    )

    monkeypatch.setattr(
        "agent_2_automation_generator.nodes.automation_executor.glob.glob",
        lambda *args, **kwargs: []
    )

    test_file = tmp_path / "test_login.spec.ts"
    test_file.write_text("test code")

    state = {
        "automated_output_file": str(test_file),
        "automation_attempts": 1
    }

    result = run_test(state)

    assert result["passed"] is True
    assert "1 passed" in result["run_result"]

    mock_subprocess.run.assert_called_once()

    command = mock_subprocess.run.call_args[0][0]

    assert "playwright" in command
    assert "test" in command
    assert "--headed" in command
    assert "--reporter=list" in command