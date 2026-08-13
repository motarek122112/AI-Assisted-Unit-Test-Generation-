"""
api.py

Phase 2 — AI Service Wrapping (required Integration Task).

Wraps the test-generation and evaluation pipeline as a FastAPI service
that accepts JSON inputs and returns model outputs (generated pytest
code, evaluation metrics, and — if the validator agent is enabled —
a pre-execution hallucination-risk prediction).

Run locally:
    export GROQ_API_KEY="your-key-here"
    uvicorn src.api:app --reload --port 8000

Then, e.g.:
    curl -X POST http://127.0.0.1:8000/generate-test \\
        -H "Content-Type: application/json" \\
        -d '{"function_name": "add", "function_source": "def add(a, b):\\n    return a + b"}'

Interactive API docs are auto-served at http://127.0.0.1:8000/docs
"""

from __future__ import annotations

import ast
import os
import sys
from pathlib import Path
from typing import Optional

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))

import llm_client  # noqa: E402
import generate_tests  # noqa: E402
import evaluate  # noqa: E402

try:
    import validator_agent  # noqa: E402
    VALIDATOR_AVAILABLE = True
except ImportError:
    VALIDATOR_AVAILABLE = False


app = FastAPI(
    title="AI-Assisted Unit Test Generation Service",
    description=(
        "Phase 2 AI service wrapper: generates pytest unit tests for a "
        "given Python function via a Groq-hosted LLM, evaluates "
        "generated tests against the project's real function/reference "
        "dataset, and (optionally) runs a second validator agent that "
        "predicts hallucination risk before execution."
    ),
    version="2.0.0",
)


# ---------------------------------------------------------------------------
# Request / response schemas
# ---------------------------------------------------------------------------

class GenerateTestRequest(BaseModel):
    function_name: str = Field(..., description="Name of the function under test")
    function_source: str = Field(..., description="Full Python source of the function")


class GenerateTestResponse(BaseModel):
    function_name: str
    generated_test_code: str
    is_valid_python: bool
    validator_prediction: Optional[dict] = None


class RunPipelineResponse(BaseModel):
    total_generated_tests: int
    passed: int
    failed_assertions: int
    malformed_generations: int
    correctness_rate_percent: float
    hallucination_rate_percent: float
    hallucinations: list


class MultiRunSummaryResponse(BaseModel):
    n_runs: int
    correctness_rate: dict
    hallucination_rate: dict
    per_function_volatility: list


# ---------------------------------------------------------------------------
# Endpoints
# ---------------------------------------------------------------------------

@app.get("/health")
def health() -> dict:
    """Basic liveness check, including whether a live Groq key is configured."""
    return {
        "status": "ok",
        "groq_api_key_configured": bool(os.environ.get("GROQ_API_KEY")),
        "validator_agent_available": VALIDATOR_AVAILABLE,
    }


@app.post("/generate-test", response_model=GenerateTestResponse)
def generate_test(req: GenerateTestRequest) -> GenerateTestResponse:
    """
    Generate a pytest test file for an arbitrary function supplied in
    the request body (not limited to the project's fixed dataset).
    """
    try:
        code = llm_client.generate_tests_for_function(
            req.function_name, req.function_source
        )
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(status_code=502, detail=f"LLM generation failed: {exc}")

    try:
        ast.parse(code)
        is_valid = True
    except SyntaxError:
        is_valid = False

    validator_result = None
    if VALIDATOR_AVAILABLE:
        try:
            validator_result = validator_agent.validate_test(
                req.function_name, req.function_source, code
            )
        except Exception:  # noqa: BLE001
            validator_result = None

    return GenerateTestResponse(
        function_name=req.function_name,
        generated_test_code=code,
        is_valid_python=is_valid,
        validator_prediction=validator_result,
    )


@app.post("/run-pipeline", response_model=RunPipelineResponse)
def run_pipeline() -> RunPipelineResponse:
    """
    Regenerate AI tests for the full project dataset and evaluate them
    end-to-end (equivalent to `python src/main.py`), returning the
    resulting metrics as JSON.
    """
    if not os.environ.get("GROQ_API_KEY"):
        raise HTTPException(
            status_code=400,
            detail="GROQ_API_KEY is not set on the server; live generation "
            "is required for this dataset (see dataset_docs/dataset_description.md).",
        )
    generate_tests.main()
    report = evaluate.run_pytest_json(ROOT / "generated_tests")
    summary = evaluate.build_summary(report)

    (ROOT / "results").mkdir(parents=True, exist_ok=True)
    (ROOT / "results" / "early_results.json").write_text(
        __import__("json").dumps(summary, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    (ROOT / "results" / "early_results.md").write_text(
        evaluate.build_markdown(summary), encoding="utf-8"
    )

    return RunPipelineResponse(**summary)


@app.get("/results/latest", response_model=RunPipelineResponse)
def latest_results() -> RunPipelineResponse:
    """Return the most recently saved single-run evaluation results."""
    path = ROOT / "results" / "early_results.json"
    if not path.exists():
        raise HTTPException(
            status_code=404,
            detail="No results yet. Call POST /run-pipeline first.",
        )
    import json

    return RunPipelineResponse(**json.loads(path.read_text(encoding="utf-8")))


@app.get("/results/multi-run", response_model=MultiRunSummaryResponse)
def multi_run_results() -> MultiRunSummaryResponse:
    """Return the aggregate statistics from the last `multi_run.py` execution."""
    path = ROOT / "results" / "multi_run_summary.json"
    if not path.exists():
        raise HTTPException(
            status_code=404,
            detail="No multi-run results yet. Run `python src/multi_run.py --runs 10` first.",
        )
    import json

    return MultiRunSummaryResponse(**json.loads(path.read_text(encoding="utf-8")))


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="127.0.0.1", port=8000)
