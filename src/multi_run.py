"""
multi_run.py

Phase 2 — Experimental Design & Analysis module.

Addresses the Phase 1 TA feedback directly: a single pipeline run
reports a single point-estimate correctness/hallucination rate, but
LLM sampling is stochastic, so that single number is not on its own a
reliable, reproducible claim. This script runs the full
generate -> evaluate pipeline N times against the live Groq API,
saves every individual run's summary, and computes aggregate
statistics (mean, standard deviation, min, max, 95% CI) for the
correctness rate and hallucination rate, plus a per-function
volatility breakdown (how often each function's generated test(s)
failed at least once across runs).

Usage:
    export GROQ_API_KEY="your-key-here"
    python src/multi_run.py --runs 10

Outputs:
    results/multi_run/run_01.json ... run_NN.json   (one summary per run)
    results/multi_run_summary.json                  (aggregate, machine-readable)
    results/multi_run_summary.md                     (aggregate, human-readable)
"""

from __future__ import annotations

import argparse
import json
import math
import os
import shutil
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
GENERATED_DIR = ROOT / "generated_tests"
RESULTS_DIR = ROOT / "results"
MULTI_RUN_DIR = RESULTS_DIR / "multi_run"

sys.path.insert(0, str(Path(__file__).resolve().parent))
import generate_tests  # noqa: E402
import evaluate  # noqa: E402


def clear_generated_tests() -> None:
    """Remove previously generated test files before a fresh run."""
    if GENERATED_DIR.exists():
        for f in GENERATED_DIR.glob("test_*.py"):
            f.unlink()
    else:
        GENERATED_DIR.mkdir(parents=True, exist_ok=True)


def run_once(attempt_number: int) -> dict[str, Any]:
    """Run one full generate+evaluate cycle and return its summary dict."""
    print(f"\n{'=' * 60}\nAttempt {attempt_number}\n{'=' * 60}")
    clear_generated_tests()
    generate_tests.main()

    report = evaluate.run_pytest_json(GENERATED_DIR)
    summary = evaluate.build_summary(report)
    summary["attempt_number"] = attempt_number
    return summary


def mean(values: list[float]) -> float:
    return sum(values) / len(values) if values else 0.0


def stdev(values: list[float]) -> float:
    if len(values) < 2:
        return 0.0
    m = mean(values)
    variance = sum((v - m) ** 2 for v in values) / (len(values) - 1)
    return math.sqrt(variance)


def confidence_interval_95(values: list[float]) -> tuple[float, float]:
    """
    Approximate 95% CI for the mean using a normal approximation
    (1.96 * standard error). Adequate for the small-N sanity check this
    project needs; not a substitute for a full statistical treatment.
    """
    if len(values) < 2:
        return (mean(values), mean(values))
    m = mean(values)
    se = stdev(values) / math.sqrt(len(values))
    margin = 1.96 * se
    return (round(m - margin, 1), round(m + margin, 1))


def aggregate(runs: list[dict[str, Any]]) -> dict[str, Any]:
    correctness = [r["correctness_rate_percent"] for r in runs]
    hallucination = [r["hallucination_rate_percent"] for r in runs]

    # Per-function volatility: for each function, how many of the N runs
    # had at least one hallucination traced back to it.
    function_failure_counts: dict[str, int] = {}
    for r in runs:
        functions_failed_this_run: set[str] = set()
        for h in r["hallucinations"]:
            # test id looks like ".../test_<function>.py::test_name" or
            # "generated_tests/test_<function>.py::test_name"
            test_id = h["test"]
            file_part = test_id.split("::", 1)[0]
            stem = Path(file_part).stem  # "test_<function>"
            func_name = stem[len("test_"):] if stem.startswith("test_") else stem
            functions_failed_this_run.add(func_name)
        for func_name in functions_failed_this_run:
            function_failure_counts[func_name] = (
                function_failure_counts.get(func_name, 0) + 1
            )

    n = len(runs)
    volatility = [
        {
            "function": func,
            "runs_with_hallucination": count,
            "runs_total": n,
            "failure_rate_percent": round(100 * count / n, 1),
        }
        for func, count in sorted(
            function_failure_counts.items(), key=lambda x: -x[1]
        )
    ]

    ci_low, ci_high = confidence_interval_95(correctness)

    return {
        "n_runs": n,
        "correctness_rate": {
            "mean": round(mean(correctness), 1),
            "stdev": round(stdev(correctness), 2),
            "min": round(min(correctness), 1) if correctness else 0.0,
            "max": round(max(correctness), 1) if correctness else 0.0,
            "ci_95": [ci_low, ci_high],
            "all_values": correctness,
        },
        "hallucination_rate": {
            "mean": round(mean(hallucination), 1),
            "stdev": round(stdev(hallucination), 2),
            "min": round(min(hallucination), 1) if hallucination else 0.0,
            "max": round(max(hallucination), 1) if hallucination else 0.0,
            "all_values": hallucination,
        },
        "per_function_volatility": volatility,
    }


def build_markdown(agg: dict[str, Any]) -> str:
    c = agg["correctness_rate"]
    h = agg["hallucination_rate"]
    lines = [
        "# Multi-Run Evaluation Summary",
        "",
        f"Number of independent live Groq runs: **{agg['n_runs']}**",
        "",
        "## Correctness rate",
        f"- Mean: **{c['mean']}%**",
        f"- Std. dev.: {c['stdev']}",
        f"- Min: {c['min']}%  |  Max: {c['max']}%",
        f"- Approx. 95% CI of the mean: [{c['ci_95'][0]}%, {c['ci_95'][1]}%]",
        f"- All values: {c['all_values']}",
        "",
        "## Hallucination rate",
        f"- Mean: **{h['mean']}%**",
        f"- Std. dev.: {h['stdev']}",
        f"- Min: {h['min']}%  |  Max: {h['max']}%",
        f"- All values: {h['all_values']}",
        "",
        "## Per-function volatility "
        "(share of runs where this function's generated test(s) hallucinated)",
        "",
        "| Function | Runs with hallucination | Failure rate |",
        "|---|---|---|",
    ]
    for row in agg["per_function_volatility"]:
        lines.append(
            f"| {row['function']} | {row['runs_with_hallucination']}/{row['runs_total']} "
            f"| {row['failure_rate_percent']}% |"
        )
    if not agg["per_function_volatility"]:
        lines.append("| _none — every run was hallucination-free_ | | |")

    return "\n".join(lines) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Run the generate+evaluate pipeline N times and "
        "aggregate correctness/hallucination statistics."
    )
    parser.add_argument(
        "--runs", type=int, default=10, help="Number of SUCCESSFUL independent runs to collect (default: 10)"
    )
    parser.add_argument(
        "--max-attempts",
        type=int,
        default=None,
        help="Give up after this many total attempts (successful + failed). "
        "Default: 3x --runs.",
    )
    args = parser.parse_args()
    max_attempts = args.max_attempts or (args.runs * 3)

    if not os.environ.get("GROQ_API_KEY"):
        raise SystemExit(
            "GROQ_API_KEY is not set. Multi-run evaluation requires the "
            "live Groq API (mock mode is single-completion and not "
            "meaningful to repeat). Set GROQ_API_KEY and re-run."
        )

    MULTI_RUN_DIR.mkdir(parents=True, exist_ok=True)

    runs: list[dict[str, Any]] = []
    failed_attempts = 0
    attempt = 0

    while len(runs) < args.runs and attempt < max_attempts:
        attempt += 1
        try:
            summary = run_once(attempt)
        except Exception as exc:  # noqa: BLE001 — intentionally broad: a single
            # bad run (e.g. a runaway generated test hanging the pytest
            # subprocess) must not take down the whole multi-run experiment.
            failed_attempts += 1
            print(
                f"\n!! Attempt {attempt} FAILED and is being skipped "
                f"({failed_attempts} failed so far): {exc}\n"
            )
            error_path = MULTI_RUN_DIR / f"attempt_{attempt:02d}_ERROR.txt"
            error_path.write_text(str(exc), encoding="utf-8")
            continue

        run_index = len(runs) + 1
        summary["run_index"] = run_index
        summary["attempt_number"] = attempt
        runs.append(summary)
        run_path = MULTI_RUN_DIR / f"run_{run_index:02d}.json"
        run_path.write_text(
            json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8"
        )
        print(
            f"Run {run_index} (attempt {attempt}): "
            f"correctness={summary['correctness_rate_percent']}% "
            f"hallucination={summary['hallucination_rate_percent']}%"
        )

    if len(runs) < args.runs:
        print(
            f"\nWARNING: only {len(runs)}/{args.runs} successful runs were "
            f"collected after {attempt} attempts ({failed_attempts} failed). "
            "Proceeding to aggregate over the successful runs actually "
            "collected; see attempt_*_ERROR.txt files in "
            f"{MULTI_RUN_DIR} for failure details."
        )

    if not runs:
        raise SystemExit(
            "No successful runs were collected at all; cannot compute "
            "aggregate statistics. See the attempt_*_ERROR.txt files for "
            "details on why every attempt failed."
        )

    agg = aggregate(runs)
    agg["successful_runs"] = len(runs)
    agg["failed_attempts"] = failed_attempts
    agg["total_attempts"] = attempt
    (RESULTS_DIR / "multi_run_summary.json").write_text(
        json.dumps(agg, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    md = build_markdown(agg)
    (RESULTS_DIR / "multi_run_summary.md").write_text(md, encoding="utf-8")

    print("\n" + md)
    print(
        "Multi-run evaluation complete. Aggregate results saved to:\n"
        f"- {RESULTS_DIR / 'multi_run_summary.json'}\n"
        f"- {RESULTS_DIR / 'multi_run_summary.md'}\n"
        f"Per-run details saved under: {MULTI_RUN_DIR}"
    )


if __name__ == "__main__":
    main()
