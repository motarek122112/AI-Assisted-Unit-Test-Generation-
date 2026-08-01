"""
generate_tests.py

Iterates over every function in functions/target_functions.py, requests
an AI-generated pytest test file for it (via llm_client), and writes the
result to generated_tests/test_<function_name>.py.
"""

import ast
import os
import sys

ROOT = os.path.join(os.path.dirname(__file__), "..")
FUNCTIONS_FILE = os.path.join(ROOT, "functions", "target_functions.py")
OUTPUT_DIR = os.path.join(ROOT, "generated_tests")

sys.path.insert(0, os.path.join(os.path.dirname(__file__)))
from llm_client import generate_tests_for_function  # noqa: E402


def extract_function_sources(filepath: str) -> dict:
    """Parse a Python file and return {function_name: source_code}."""
    with open(filepath, "r", encoding="utf-8") as f:
        source = f.read()
    tree = ast.parse(source)
    sources = {}
    for node in tree.body:
        if isinstance(node, ast.FunctionDef):
            sources[node.name] = ast.get_source_segment(source, node)
    return sources


def main():
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    function_sources = extract_function_sources(FUNCTIONS_FILE)

    print(f"Found {len(function_sources)} functions to generate tests for.\n")

    for name, source in function_sources.items():
        print(f"Generating tests for: {name}()")
        try:
            test_code = generate_tests_for_function(name, source)
        except Exception as exc:
            print(f" ERROR: Could not generate tests for {name}: {exc}")
            continue
        try:
            ast.parse(test_code)
        except SyntaxError as exc:
            print(f"  ERROR: invalid Python generated for {name}: {exc}")
            continue
        out_path = os.path.join(OUTPUT_DIR, f"test_{name}.py")
        with open(out_path, "w", encoding="utf-8") as f:
            f.write(test_code.strip() + "\n")
        print(f"  -> wrote {out_path}")

    print("\nDone. Generated test files are in generated_tests/")


if __name__ == "__main__":
    main()
