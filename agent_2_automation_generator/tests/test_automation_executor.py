from unittest.mock import MagicMock

from nodes.automation_executor import run_test


def test_run_test_passed(monkeypatch, tmp_path, capsys):
    mock_process = MagicMock()
    mock_process.stdout = iter(["Running 1 test\n", "1 passed\n"])
    mock_process.wait.return_value = 0

    mock_subprocess = MagicMock()
    mock_subprocess.PIPE = object()
    mock_subprocess.STDOUT = object()
    mock_subprocess.Popen.return_value = mock_process

    monkeypatch.setattr(
        "nodes.automation_executor.subprocess",
        mock_subprocess
    )

    monkeypatch.setattr(
        "nodes.automation_executor.glob.glob",
        lambda *args, **kwargs: []
    )

    project_path = tmp_path / "playwright-project"
    test_file = project_path / "tests" / "test_login.spec.ts"
    test_file.parent.mkdir(parents=True)
    test_file.write_text("test code")

    state = {
        "automated_output_file": str(test_file),
        "playwright_project_path": str(project_path),
        "automation_attempts": 1
    }

    result = run_test(state)

    assert result["passed"] is True
    assert "1 passed" in result["run_result"]
    assert "Running 1 test" in capsys.readouterr().out

    mock_subprocess.Popen.assert_called_once()

    command = mock_subprocess.Popen.call_args[0][0]

    assert "playwright" in command
    assert "test" in command
    assert "--headed" in command
    assert "--reporter=list" in command
    assert command[3] == "tests/test_login.spec.ts"
    assert mock_subprocess.Popen.call_args.kwargs["cwd"] == project_path.resolve()
