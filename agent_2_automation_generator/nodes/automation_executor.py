import os
import subprocess
import glob

from ..graph.state import Agent2State


def run_test(state: Agent2State) -> Agent2State:
    print(f"Running the generated test (attempt {state['automation_attempts']})...")
    npx_command = "npx.cmd" if os.name == "nt" else "npx"
    project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
    test_file = os.path.relpath(state["automated_output_file"], project_root).replace(os.sep, "/")
    result = subprocess.run(
        [
            npx_command,
            "playwright",
            "test",
            test_file,
            "--headed",
            "--reporter=list",
        ],
        cwd=project_root,
        capture_output=True,
        text=True,
    )
    passed = result.returncode == 0
    run_result = result.stdout + result.stderr
    print("Test PASSED" if passed else "Test FAILED")
    if not passed:
        print(f"Playwright output:\n{run_result}")

    test_results_dir = os.path.join(project_root, "test-results")
    for context_file in glob.glob(
        os.path.join(test_results_dir, "**", "error-context.md"),
        recursive=True,
    ):
        with open(context_file, encoding="utf-8") as file:
            run_result += "\n\nPage at the moment of failure:\n" + file.read()

    return {"run_result": run_result, "passed": passed}