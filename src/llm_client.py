"""
llm_client.py

Groq API client for generating pytest test files for functions located in:

    functions/target_functions.py

Two modes:
1. LIVE MODE:
   Used automatically when GROQ_API_KEY is set.
2. MOCK MODE:
   Used when no API key is available, using recorded completions.
"""

from __future__ import annotations

import ast
import os
import re
import textwrap
from typing import Final


MODEL_NAME: Final[str] = os.environ.get(
    "GROQ_MODEL",
    "openai/gpt-oss-20b",
)

MAX_ATTEMPTS: Final[int] = int(
    os.environ.get("GROQ_MAX_ATTEMPTS", "3")
)

TEMPERATURE: Final[float] = float(
    os.environ.get("GROQ_TEMPERATURE", "0.1")
)

MAX_COMPLETION_TOKENS: Final[int] = int(
    os.environ.get("GROQ_MAX_TOKENS", "2500")
)

def _build_prompt(
    function_name: str,
    function_source: str,
) -> str:
    """
    Build a strict prompt for Groq.
    """
    return textwrap.dedent(
        f"""
        Generate one complete pytest file for the Python function below.

        Function name:
        {function_name}

        Function source:
        ```python
        {function_source}
        ```

        Strict requirements:

        1. Return executable Python code only.
        2. Do not return Markdown code fences.
        3. Do not include explanations, headings, notes, or analysis.
        4. Import pytest only when needed.
        5. The function is located in:
           functions/target_functions.py
        6. Import the function exactly like this:
           from functions.target_functions import {function_name}
        7. Never use:
           from target_functions import {function_name}
        8. Generate exactly 3 to 5 focused pytest test functions.
        9. Every test function name must begin with test_.
        10. Include:
            - normal behavior
            - one useful edge case
            - one invalid-input case only if the behavior is clear
        11. Do not invent arguments, keyword parameters, or features that
            are not present in the function source.
        12. Do not use NumPy, pandas, Hypothesis, custom classes,
            performance benchmarks, network access, file access, or sleeps.
        13. Keep the entire file under 80 lines.
        14. The final output must be syntactically valid Python.
        """
    ).strip()


def _extract_python_code(raw_text: str) -> str:
    """
    Extract clean Python code from the model response.
    """
    text = raw_text.strip()

    if not text:
        return ""

    fenced_match = re.search(
        r"```(?:python)?\s*(.*?)```",
        text,
        flags=re.DOTALL | re.IGNORECASE,
    )

    if fenced_match:
        text = fenced_match.group(1).strip()

    lines = text.splitlines()

    start_index: int | None = None

    for index, line in enumerate(lines):
        stripped = line.lstrip()

        if (
            stripped.startswith("import ")
            or stripped.startswith("from ")
            or stripped.startswith("def ")
            or stripped.startswith("#")
        ):
            start_index = index
            break

    if start_index is not None:
        lines = lines[start_index:]

    return "\n".join(lines).strip()


def _validate_generated_code(
    code: str,
    function_name: str,
) -> tuple[bool, str]:
    """
    Validate syntax, import path, and test count.
    """
    if not code:
        return False, "The model returned empty output."

    try:
        tree = ast.parse(code)
    except SyntaxError as exc:
        return (
            False,
            f"SyntaxError: {exc.msg} at line {exc.lineno}.",
        )

    required_import = (
        f"from functions.target_functions import {function_name}"
    )

    if required_import not in code:
        return (
            False,
            "Missing required import: "
            f"{required_import}",
        )

    wrong_import_pattern = re.compile(
        rf"from\s+target_functions\s+import\s+{re.escape(function_name)}"
    )

    if wrong_import_pattern.search(code):
        return (
            False,
            "The generated file used the wrong import path.",
        )

    test_functions = [
        node
        for node in tree.body
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
        and node.name.startswith("test_")
    ]

    if not 3 <= len(test_functions) <= 5:
        return (
            False,
            "Expected 3 to 5 test functions, but received "
            f"{len(test_functions)}.",
        )

    return True, ""


def _call_live_model(
    function_name: str,
    function_source: str,
) -> str:
    """
    Call Groq and return validated pytest code.
    """
    from groq import Groq

    api_key = os.environ.get("GROQ_API_KEY")

    if not api_key:
        raise RuntimeError(
            "GROQ_API_KEY is not set."
        )

    client = Groq(api_key=api_key)
    prompt = _build_prompt(function_name, function_source)

    last_error = "Unknown error."

    for attempt in range(1, MAX_ATTEMPTS + 1):
        response = client.chat.completions.create(
            model=MODEL_NAME,
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are a Python unit-test generator. "
                        "Return only one complete executable pytest file. "
                        "Follow the required import path and test-count "
                        "constraints exactly."
                    ),
                },
                {
                    "role": "user",
                    "content": prompt,
                },
            ],
            temperature=TEMPERATURE,
            max_completion_tokens=MAX_COMPLETION_TOKENS,
            reasoning_effort="low",
        )

        raw_text = response.choices[0].message.content or ""
        code = _extract_python_code(raw_text)

        is_valid, validation_error = _validate_generated_code(
            code,
            function_name,
        )

        if is_valid:
            print(
                f"  Live Groq output validated "
                f"(attempt {attempt}/{MAX_ATTEMPTS})."
            )
            return code

        last_error = validation_error

        print(
            f"  Attempt {attempt}/{MAX_ATTEMPTS} rejected: "
            f"{validation_error}"
        )

        prompt += textwrap.dedent(
            f"""

            Your previous answer was rejected for this reason:
            {validation_error}

            Generate the complete file again and follow every requirement.
            """
        )

    raise RuntimeError(
        f"Groq failed to generate valid tests for {function_name} "
        f"after {MAX_ATTEMPTS} attempts. "
        f"Last error: {last_error}"
    )


# ---------------------------------------------------------------------------
# MOCK MODE
# ---------------------------------------------------------------------------

_MOCK_COMPLETIONS = {
    # NOTE: This dataset was expanded to 20 real functions sourced from
    # HumanEval (see dataset_docs/dataset_description.md). The mock
    # completions previously recorded here were written for the
    # original 10 hand-authored functions and do not match this
    # dataset's function names/signatures, so they have been removed
    # rather than left in place to silently mislead. Live mode
    # (GROQ_API_KEY set) is required to run the pipeline against this
    # expanded dataset; see generate_tests_for_function() below for the
    # resulting error message when no key is configured.
}


def generate_tests_for_function(
    function_name: str,
    function_source: str,
) -> str:
    """
    Generate tests using live Groq when the API key exists,
    otherwise use the recorded mock output.
    """
    if os.environ.get("GROQ_API_KEY"):
        return _call_live_model(
            function_name=function_name,
            function_source=function_source,
        )

    if function_name not in _MOCK_COMPLETIONS:
        raise KeyError(
            f"No mock completion recorded for '{function_name}'. "
            "This 20-function real-data dataset (see "
            "dataset_docs/dataset_description.md) requires a live Groq "
            "run: set the GROQ_API_KEY environment variable (a free key "
            "is available at https://console.groq.com) and re-run "
            "src/main.py."
        )

    return textwrap.dedent(
        _MOCK_COMPLETIONS[function_name]
    ).strip()