import glob
import os
import subprocess
from pathlib import Path

from graph.state import Agent2State


def run_test(state: Agent2State) -> Agent2State:
    print(f"Running the generated test (attempt {state['automation_attempts']})...")
    npx_command = "npx.cmd" if os.name == "nt" else "npx"
    project_root = Path(state["playwright_project_path"]).resolve()
    test_file = os.path.relpath(state["automated_output_file"], project_root).replace(os.sep, "/")
    process = subprocess.Popen(
        [
            npx_command,
            "playwright",
            "test",
            test_file,
            "--headed",
            "--reporter=list",
        ],
        cwd=project_root,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        bufsize=1,
    )
    output_lines = []
    for line in process.stdout:
        print(line, end="", flush=True)
        output_lines.append(line)
    return_code = process.wait()
    passed = return_code == 0
    run_result = "".join(output_lines)
    print("Test PASSED" if passed else "Test FAILED")

    test_results_dir = project_root / "test-results"
    for context_file in glob.glob(
        str(test_results_dir / "**" / "error-context.md"),
        recursive=True,
    ):
        with open(context_file, encoding="utf-8") as file:
            run_result += "\n\nPage at the moment of failure:\n" + file.read()

    return {"run_result": run_result, "passed": passed}
