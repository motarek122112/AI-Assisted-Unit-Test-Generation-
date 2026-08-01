"""
main.py

Runs the complete Phase 1 MVP pipeline end-to-end:
  1. Generate AI-authored unit tests for every function in the dataset.
  2. Evaluate the generated tests against the ground-truth functions.
  3. Print and persist the early-results summary.

Usage:
    python3 src/main.py
"""

import subprocess
import sys
import os

HERE = os.path.dirname(__file__)


def run(script_name: str):
    print(f"\n{'=' * 60}\nRunning {script_name}\n{'=' * 60}")
    result = subprocess.run([sys.executable, os.path.join(HERE, script_name)])
    if result.returncode != 0:
        print(f"WARNING: {script_name} exited with code {result.returncode}")


if __name__ == "__main__":
    run("generate_tests.py")
    run("evaluate.py")
    print("\nPipeline complete. See results/early_results.md and results/early_results.json")
