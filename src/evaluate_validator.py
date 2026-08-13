"""
evaluate_validator.py

Phase 2 — Validation of AI Output (hallucination analysis), extending
the Phase 1 report's stated plan (Section VI, "On classification
metrics"): the validator agent (src/validator_agent.py) predicts,
WITHOUT executing anything, whether each generated test file is likely
to contain a hallucinated assertion. This script compares those
predictions against the real, executed pytest outcome (the ground
truth established by src/evaluate.py) and reports precision, recall,
F1, and accuracy for the validator as a hallucination-detection
classifier.

Usage:
    export GROQ_API_KEY="your-key-here"
    python src/generate_tests.py     # (re)generate the AI test files
    python src/evaluate_validator.py

Outputs:
    results/validator_evaluation.json
    results/validator_evaluation.md
"""

from __future__ import annotations

import ast
import json
import os
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
FUNCTIONS_FILE = ROOT / "functions" / "target_functions.py"
GENERATED_DIR = ROOT / "generated_tests"
RESULTS_DIR = ROOT / "results"

sys.path.insert(0, str(Path(__file__).resolve().parent))
import generate_tests as gt  # noqa: E402
import evaluate  # noqa: E402
import validator_agent  # noqa: E402


def ground_truth_labels(report: dict[str, Any]) -> dict[str, bool]:
    """
    Return {function_name: had_at_least_one_real_hallucination} using the
    executed pytest report (the actual, ground-truth outcome).
    """
    summary = evaluate.build_summary(report)
    failed_functions: set[str] = set()
    for h in summary["hallucinations"]:
        file_part = h["test"].split("::", 1)[0]
        stem = Path(file_part).stem
        func = stem[len("test_"):] if stem.startswith("test_") else stem
        failed_functions.add(func)

    all_functions = {
        p.stem[len("test_"):]
        for p in GENERATED_DIR.glob("test_*.py")
        if p.stem.startswith("test_")
    }
    return {f: (f in failed_functions) for f in all_functions}


def main() -> None:
    if not os.environ.get("GROQ_API_KEY"):
        raise SystemExit(
            "GROQ_API_KEY is not set; the validator agent requires the "
            "live Groq API."
        )

    if not list(GENERATED_DIR.glob("test_*.py")):
        raise SystemExit(
            "No generated tests found. Run `python src/generate_tests.py` first."
        )

    function_sources = gt.extract_function_sources(str(FUNCTIONS_FILE))

    print("Running ground-truth evaluation (executing all generated tests)...")
    report = evaluate.run_pytest_json(GENERATED_DIR)
    truth = ground_truth_labels(report)

    predictions: dict[str, dict] = {}
    print("Running validator agent predictions (no execution)...\n")
    for test_file in sorted(GENERATED_DIR.glob("test_*.py")):
        func_name = test_file.stem[len("test_"):]
        if func_name not in function_sources:
            continue

        test_code = test_file.read_text(encoding="utf-8")
        result = validator_agent.validate_test(
            func_name, function_sources[func_name], test_code
        )
        verdict = result["validator_result"] or {}
        predicted = bool(verdict.get("likely_hallucination"))
        predictions[func_name] = {
            "predicted_hallucination": predicted,
            "actual_hallucination": truth.get(func_name, False),
            "confidence": verdict.get("confidence"),
            "explanation": verdict.get("explanation"),
        }
        print(
            f"  {func_name}: predicted={predicted} "
            f"actual={truth.get(func_name, False)}"
        )

    tp = sum(
        1
        for v in predictions.values()
        if v["predicted_hallucination"] and v["actual_hallucination"]
    )
    fp = sum(
        1
        for v in predictions.values()
        if v["predicted_hallucination"] and not v["actual_hallucination"]
    )
    fn = sum(
        1
        for v in predictions.values()
        if not v["predicted_hallucination"] and v["actual_hallucination"]
    )
    tn = sum(
        1
        for v in predictions.values()
        if not v["predicted_hallucination"] and not v["actual_hallucination"]
    )

    precision = tp / (tp + fp) if (tp + fp) else 0.0
    recall = tp / (tp + fn) if (tp + fn) else 0.0
    f1 = (
        2 * precision * recall / (precision + recall)
        if (precision + recall)
        else 0.0
    )
    accuracy = (tp + tn) / len(predictions) if predictions else 0.0

    metrics = {
        "confusion_matrix": {"tp": tp, "fp": fp, "fn": fn, "tn": tn},
        "precision": round(precision, 3),
        "recall": round(recall, 3),
        "f1": round(f1, 3),
        "accuracy": round(accuracy, 3),
        "n_functions": len(predictions),
        "per_function": predictions,
    }

    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    (RESULTS_DIR / "validator_evaluation.json").write_text(
        json.dumps(metrics, indent=2, ensure_ascii=False), encoding="utf-8"
    )

    md = [
        "# Validator Agent Evaluation",
        "",
        f"- **Precision:** {metrics['precision']}",
        f"- **Recall:** {metrics['recall']}",
        f"- **F1:** {metrics['f1']}",
        f"- **Accuracy:** {metrics['accuracy']}",
        (
            f"- **Confusion matrix:** TP={tp}, FP={fp}, FN={fn}, TN={tn} "
            f"(N={len(predictions)} functions)"
        ),
        "",
        "## Per-function predictions",
        "",
        "| Function | Predicted | Actual | Confidence |",
        "|---|---|---|---|",
    ]
    for func, v in sorted(predictions.items()):
        md.append(
            f"| {func} | {v['predicted_hallucination']} | "
            f"{v['actual_hallucination']} | {v['confidence']} |"
        )
    md_text = "\n".join(md) + "\n"
    (RESULTS_DIR / "validator_evaluation.md").write_text(md_text, encoding="utf-8")

    print("\n" + md_text)
    print(
        "Validator evaluation complete. Results saved to:\n"
        f"- {RESULTS_DIR / 'validator_evaluation.json'}\n"
        f"- {RESULTS_DIR / 'validator_evaluation.md'}"
    )


if __name__ == "__main__":
    main()
