"""
evaluate.py

Automatic output checker for Phase 1.

This script:
- Runs all AI-generated pytest files inside generated_tests/
- Counts passed tests
- Counts assertion-level failures
- Detects malformed files that fail during pytest collection
- Computes correctness and hallucination rates
- Saves results in JSON and Markdown formats

Usage:
    python src/evaluate.py

Outputs:
    results/early_results.json
    results/early_results.md
"""
# Improved hallucination reporting.

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parent.parent
GENERATED_DIR = ROOT / "generated_tests"
RESULTS_DIR = ROOT / "results"


def count_test_functions(filepath: Path) -> list[str]:
    """
    Statically find test function names inside a Python file.

    Regex is used instead of ast.parse so that test functions can still
    be counted even when another part of the generated file contains a
    syntax error.
    """
    try:
        content = filepath.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        content = filepath.read_text(
            encoding="utf-8",
            errors="replace",
        )

    return re.findall(
        r"^\s*def\s+(test_[A-Za-z0-9_]*)\s*\(",
        content,
        flags=re.MULTILINE,
    )


class PytestExecutionTimeoutError(RuntimeError):
    """
    Raised when the pytest subprocess itself does not return within the
    hard wall-clock timeout below. This is a distinct failure mode from
    a normal per-test timeout (--timeout=N, handled by pytest-timeout):
    it exists as a safety net for cases where a single CPU-bound
    generated test (e.g. a naive-recursive fib(35) call, which is
    exponential-time and can run for minutes) causes the whole pytest
    process to become unresponsive rather than cleanly failing that one
    test. Callers (see src/multi_run.py) catch this and skip to the
    next run instead of the whole experiment crashing.
    """


# Hard wall-clock ceiling for the entire pytest subprocess, independent
# of the per-test --timeout below. Generously large so it essentially
# never fires for well-behaved test files, but guarantees the pipeline
# cannot hang indefinitely on a single pathological generated test.
PYTEST_SUBPROCESS_TIMEOUT_SECONDS = 300


def run_pytest_json(target_dir: Path) -> dict[str, Any]:
    """
    Run pytest and return the generated JSON report.

    --continue-on-collection-errors allows pytest to continue evaluating
    valid generated files even when one generated file contains a syntax
    or import error.
    """
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)

    report_path = RESULTS_DIR / "_pytest_report.json"

    if report_path.exists():
        report_path.unlink()

    command = [
        sys.executable,
        "-m",
        "pytest",
        str(target_dir),
        "-q",
        "--tb=line",
        "--continue-on-collection-errors",
        "--timeout=8",
        "--timeout-method=thread",
        "--json-report",
        f"--json-report-file={report_path}",
    ]

    try:
        completed = subprocess.run(
            command,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            cwd=str(ROOT),
            timeout=PYTEST_SUBPROCESS_TIMEOUT_SECONDS,
        )
    except subprocess.TimeoutExpired as exc:
        raise PytestExecutionTimeoutError(
            "The pytest subprocess did not finish within "
            f"{PYTEST_SUBPROCESS_TIMEOUT_SECONDS}s and was killed. This "
            "usually means a generated test called a naive-recursive "
            "function (e.g. fib) with an input large enough to make it "
            "exponential-time (pytest-timeout's thread-based per-test "
            "timeout cannot forcibly stop a pure-Python CPU-bound loop "
            "on Windows, only flag it). This run is being skipped; see "
            "src/multi_run.py, which treats this as a recoverable "
            "per-run failure rather than aborting the whole experiment.\n\n"
            f"Partial stdout (may be empty): {exc.stdout}\n"
            f"Partial stderr (may be empty): {exc.stderr}"
        ) from exc

    if not report_path.exists():
        raise RuntimeError(
            "pytest-json-report did not produce a report file.\n"
            "Make sure pytest and pytest-json-report are installed.\n\n"
            f"Pytest stdout:\n{completed.stdout}\n\n"
            f"Pytest stderr:\n{completed.stderr}"
        )

    try:
        return json.loads(report_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise RuntimeError(
            f"Could not parse pytest JSON report: {exc}"
        ) from exc


def extract_hallucination_reason(
    test_file_path: Path,
    test_name: str,
) -> str:
    """
    Find comments directly above a generated test function.

    Supported labels include:
    - # HALLUCINATION:
    - # MALFORMED GENERATION:
    - Any other comment placed immediately above the test
    """
    if not test_file_path.exists():
        return ""

    try:
        lines = test_file_path.read_text(encoding="utf-8").splitlines()
    except UnicodeDecodeError:
        lines = test_file_path.read_text(
            encoding="utf-8",
            errors="replace",
        ).splitlines()

    function_pattern = re.compile(
        rf"^\s*def\s+{re.escape(test_name)}\s*\("
    )

    for index, line in enumerate(lines):
        if not function_pattern.search(line):
            continue

        comment_lines: list[str] = []
        current = index - 1

        while current >= 0:
            stripped = lines[current].strip()

            if not stripped:
                if comment_lines:
                    break
                current -= 1
                continue

            if stripped.startswith("#"):
                cleaned = stripped.lstrip("#").strip()
                comment_lines.insert(0, cleaned)
                current -= 1
                continue

            break

        return " ".join(comment_lines)

    return ""


def resolve_test_file(nodeid: str) -> Path:
    """
    Convert a pytest node ID file section into an absolute Path.
    """
    file_part = nodeid.split("::", maxsplit=1)[0]
    path = Path(file_part)

    if path.is_absolute():
        return path

    return ROOT / path


def get_last_error_line(test: dict[str, Any]) -> str:
    """
    Extract the most useful final line from a pytest failure.
    """
    for stage in ("call", "setup", "teardown"):
        stage_data = test.get(stage)

        if not isinstance(stage_data, dict):
            continue

        longrepr = stage_data.get("longrepr")

        if longrepr:
            lines = str(longrepr).strip().splitlines()
            if lines:
                return lines[-1]

    return ""


def build_summary(report: dict[str, Any]) -> dict[str, Any]:
    """
    Transform the raw pytest JSON report into project evaluation metrics.
    """
    pytest_summary = report.get("summary", {})

    passed = int(pytest_summary.get("passed", 0))

    assertion_failed = (
        int(pytest_summary.get("failed", 0))
        + int(pytest_summary.get("error", 0))
    )

    hallucinations: list[dict[str, str]] = []

    # Assertion-level failures.
    for test in report.get("tests", []):
        if test.get("outcome") == "passed":
            continue

        nodeid = str(test.get("nodeid", "unknown"))
        parts = nodeid.split("::", maxsplit=1)

        test_name = parts[1] if len(parts) == 2 else "unknown_test"
        test_file = resolve_test_file(nodeid)

        reason = extract_hallucination_reason(
            test_file,
            test_name,
        )

        hallucinations.append(
            {
                "test": nodeid,
                "type": "Semantic (assertion failure)",
                "declared_reason": (
                    reason
                    or "Unannotated failure; inspect the runtime message."
                ),
                "error": get_last_error_line(test),
            }
        )

    # Collection failures, such as syntax or import errors.
    malformed_count = 0

    for collector in report.get("collectors", []):
        if collector.get("outcome") != "failed":
            continue

        nodeid = str(collector.get("nodeid", ""))
        test_file = resolve_test_file(nodeid)

        if not test_file.exists():
            continue

        test_names = count_test_functions(test_file)

        collector_longrepr = str(
            collector.get("longrepr", "")
        ).strip()

        collector_lines = collector_longrepr.splitlines()
        crash_line = collector_lines[-1] if collector_lines else ""

        # If no valid-looking test function could be found, count the file
        # itself as one malformed generation.
        if not test_names:
            hallucinations.append(
                {
                    "test": nodeid,
                    "type": "Malformed / syntax error (collection failure)",
                    "declared_reason": (
                        "Generated file could not be collected and no "
                        "valid test function definition was detected."
                    ),
                    "error": crash_line,
                }
            )
            malformed_count += 1
            continue

        for test_name in test_names:
            reason = extract_hallucination_reason(
                test_file,
                test_name,
            )

            hallucinations.append(
                {
                    "test": f"{nodeid}::{test_name}",
                    "type": "Malformed / syntax error (collection failure)",
                    "declared_reason": (
                        reason
                        or "Unannotated malformed generation."
                    ),
                    "error": crash_line,
                }
            )

            malformed_count += 1

    total = passed + assertion_failed + malformed_count

    correctness_rate = (
        round(100 * passed / total, 1)
        if total
        else 0.0
    )

    hallucination_rate = (
        round(100 * len(hallucinations) / total, 1)
        if total
        else 0.0
    )

    return {
        "total_generated_tests": total,
        "passed": passed,
        "failed_assertions": assertion_failed,
        "malformed_generations": malformed_count,
        "correctness_rate_percent": correctness_rate,
        "hallucination_rate_percent": hallucination_rate,
        "hallucinations": hallucinations,
    }


def build_markdown(summary: dict[str, Any]) -> str:
    """
    Create the human-readable Markdown report.
    """
    lines = [
        "# Early Results — AI-Generated Unit Test Evaluation",
        "",
        (
            f"- **Total AI-generated test cases:** "
            f"{summary['total_generated_tests']}"
        ),
        f"- **Passed:** {summary['passed']}",
        (
            f"- **Failed (assertion-level):** "
            f"{summary['failed_assertions']}"
        ),
        (
            f"- **Malformed (collection/syntax error):** "
            f"{summary['malformed_generations']}"
        ),
        (
            f"- **Correctness rate:** "
            f"{summary['correctness_rate_percent']}%"
        ),
        (
            f"- **Hallucination rate:** "
            f"{summary['hallucination_rate_percent']}%"
        ),
        "",
        "## Documented Hallucinations / Errors",
        "",
    ]

    hallucinations = summary["hallucinations"]

    if not hallucinations:
        lines.append("_None detected in this run._")
    else:
        for hallucination in hallucinations:
            lines.append(
                f"- **{hallucination['test']}** "
                f"_({hallucination['type']})_"
            )
            lines.append(
                f"  - Reason: "
                f"{hallucination['declared_reason']}"
            )

            if hallucination["error"]:
                safe_error = hallucination["error"].replace("`", "'")
                lines.append(
                    f"  - Runtime/parse message: `{safe_error}`"
                )

    return "\n".join(lines) + "\n"


def main() -> None:
    """
    Run evaluation and save all result files.
    """
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)

    if not GENERATED_DIR.exists():
        raise FileNotFoundError(
            f"Generated tests directory was not found: {GENERATED_DIR}"
        )

    generated_files = list(GENERATED_DIR.glob("test_*.py"))

    if not generated_files:
        raise RuntimeError(
            "No generated test files were found. "
            "Run python src/generate_tests.py first."
        )

    report = run_pytest_json(GENERATED_DIR)
    summary = build_summary(report)
    markdown_report = build_markdown(summary)

    json_output = RESULTS_DIR / "early_results.json"
    markdown_output = RESULTS_DIR / "early_results.md"

    json_output.write_text(
        json.dumps(
            summary,
            indent=2,
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )

    markdown_output.write_text(
        markdown_report,
        encoding="utf-8",
    )

    print(markdown_report)
    print(
        "Evaluation complete. Results saved to:\n"
        f"- {json_output}\n"
        f"- {markdown_output}"
    )


if __name__ == "__main__":
    main()