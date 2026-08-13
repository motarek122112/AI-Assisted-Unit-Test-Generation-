"""
validator_agent.py

Phase 2 — Multi-Agent Workflow (optional, +1% bonus).

Implements a two-agent LangGraph workflow on top of the existing
single-agent pipeline (src/llm_client.py, "the generator"):

    generate --> validate --> (refine if flagged) --> END

- Generator agent (existing): src/llm_client.generate_tests_for_function
  writes a pytest test file for a function, given only its source.
- Validator agent (new): a second, independent LLM call is shown the
  SAME function source plus the generator's test code, and asked to
  judge — WITHOUT executing anything — whether each assertion is
  actually correct, flagging any it believes are wrong (a prediction
  task, not a re-execution). This is the "downstream classifier"
  described in the Phase 1 report (Section VI, "On classification
  metrics"): its predictions are compared against the real pytest
  outcome (Section V-B ground truth) to compute precision, recall, and
  F1 for the validator itself in Phase 2's evaluation.
- Refiner step: if the validator flags an assertion as likely wrong,
  the generator agent is re-prompted once with the validator's
  critique, attempting a single refinement pass (mirroring the
  "iterative test refiner" pattern used by ChatTester [Yuan et al.,
  2024], cited in the Phase 1 literature review).

This module is intentionally provider-agnostic at the LLM level: both
agents call the same Groq-hosted model via llm_client, just with
different prompts and different roles in the graph.
"""

from __future__ import annotations

import json
import os
import re
import textwrap
from typing import Optional, TypedDict

from langgraph.graph import StateGraph, END

import llm_client


VALIDATOR_PROMPT_TEMPLATE = textwrap.dedent("""\
    You are a strict code reviewer. You will NOT execute any code.
    Given a Python function and a pytest test file written for it,
    decide whether the test assertions are logically consistent with
    the function's exact source code as written (not what the function
    "should" do, but what it actually does).

    Function source:
    ```python
    {function_source}
    ```

    Generated test file:
    ```python
    {test_code}
    ```

    Respond with ONLY a JSON object (no prose, no markdown fences) in
    exactly this shape:
    {{
      "likely_hallucination": true or false,
      "confidence": a number from 0.0 to 1.0,
      "flagged_assertions": ["<short description of any assertion you
          believe is wrong, tracing the exact source logic>", ...],
      "explanation": "<one or two sentences>"
    }}
""")

REFINE_PROMPT_TEMPLATE = textwrap.dedent("""\
    You previously wrote this pytest test file for the function below,
    but a reviewer flagged possible mistakes. Rewrite the test file,
    fixing only the flagged assertions by tracing the function's exact
    source code. Keep the rest of the file unchanged where reasonable.
    Return ONLY valid Python code, no prose, no markdown fences.

    Function source:
    ```python
    {function_source}
    ```

    Original test file:
    ```python
    {test_code}
    ```

    Reviewer's flagged issues:
    {flagged_assertions}
""")


class ValidatorState(TypedDict):
    function_name: str
    function_source: str
    test_code: str
    validator_result: Optional[dict]
    refined_test_code: Optional[str]


def _parse_validator_json(raw: str) -> dict:
    """Best-effort extraction of the validator's JSON verdict."""
    raw = raw.strip()
    if raw.startswith("```"):
        raw = re.sub(r"^```[a-zA-Z]*\n?", "", raw)
        raw = re.sub(r"```$", "", raw).strip()
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        match = re.search(r"\{.*\}", raw, flags=re.DOTALL)
        if match:
            try:
                return json.loads(match.group(0))
            except json.JSONDecodeError:
                pass
        return {
            "likely_hallucination": None,
            "confidence": 0.0,
            "flagged_assertions": [],
            "explanation": f"Could not parse validator output: {raw[:200]}",
        }


def _call_llm_raw(prompt: str) -> str:
    """Direct single-prompt call to the same Groq-hosted model, reusing
    llm_client's configured model/client rather than the fixed unit-test
    prompt template."""
    from groq import Groq

    client = Groq()
    response = client.chat.completions.create(
        model=llm_client.MODEL_NAME,
        max_tokens=800,
        messages=[{"role": "user", "content": prompt}],
    )
    return (response.choices[0].message.content or "").strip()


def _node_validate(state: ValidatorState) -> ValidatorState:
    prompt = VALIDATOR_PROMPT_TEMPLATE.format(
        function_source=state["function_source"],
        test_code=state["test_code"],
    )
    raw = _call_llm_raw(prompt)
    state["validator_result"] = _parse_validator_json(raw)
    return state


def _node_refine(state: ValidatorState) -> ValidatorState:
    result = state["validator_result"] or {}
    if not result.get("likely_hallucination"):
        state["refined_test_code"] = state["test_code"]
        return state

    prompt = REFINE_PROMPT_TEMPLATE.format(
        function_source=state["function_source"],
        test_code=state["test_code"],
        flagged_assertions="\n".join(
            f"- {a}" for a in result.get("flagged_assertions", [])
        )
        or "(no specific assertions listed; re-check the whole file)",
    )
    refined = _call_llm_raw(prompt)
    if refined.startswith("```"):
        refined = re.sub(r"^```[a-zA-Z]*\n?", "", refined)
        refined = re.sub(r"```$", "", refined).strip()
    state["refined_test_code"] = refined
    return state


def _route_after_validate(state: ValidatorState) -> str:
    result = state["validator_result"] or {}
    return "refine" if result.get("likely_hallucination") else "end"


def build_graph():
    graph = StateGraph(ValidatorState)
    graph.add_node("validate", _node_validate)
    graph.add_node("refine", _node_refine)
    graph.set_entry_point("validate")
    graph.add_conditional_edges(
        "validate", _route_after_validate, {"refine": "refine", "end": END}
    )
    graph.add_edge("refine", END)
    return graph.compile()


_compiled_graph = None


def validate_test(function_name: str, function_source: str, test_code: str) -> dict:
    """
    Public entry point used by src/api.py and src/evaluate_with_validator.py.
    Runs the validator (and, if triggered, the refiner) on one generated
    test file and returns a dict with the validator's verdict and,
    if applicable, the refined test code.
    """
    global _compiled_graph
    if _compiled_graph is None:
        _compiled_graph = build_graph()

    initial_state: ValidatorState = {
        "function_name": function_name,
        "function_source": function_source,
        "test_code": test_code,
        "validator_result": None,
        "refined_test_code": None,
    }
    final_state = _compiled_graph.invoke(initial_state)
    return {
        "validator_result": final_state["validator_result"],
        "refined_test_code": final_state.get("refined_test_code"),
    }


if __name__ == "__main__":
    # Quick manual smoke test (requires GROQ_API_KEY).
    if not os.environ.get("GROQ_API_KEY"):
        raise SystemExit("Set GROQ_API_KEY to run this smoke test.")

    demo_function = "def add(a, b):\n    return a + b\n"
    demo_test = (
        "def test_add():\n"
        "    assert add(2, 3) == 5\n"
        "    assert add(-1, -1) == -2\n"
    )
    result = validate_test("add", demo_function, demo_test)
    print(json.dumps(result, indent=2))
