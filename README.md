# AI-Assisted Unit Test Generation — Phase 1 Prototype (v2: Real Dataset)

SW 403 — AI in Modern Software Engineering — Summer 2026
Zewail City of Science and Technology, School of Computational Sciences and AI

## What changed from v1

The dataset was upgraded from 10 hand-authored functions to **20 real
functions sourced from HumanEval** (OpenAI's public, MIT-licensed code
benchmark). See `dataset_docs/dataset_description.md` for full details,
selection rationale, and licensing. Everything else (pipeline
structure, Groq-based generation, pytest-based evaluation) is
unchanged from v1.

## What this prototype does

Given the dataset of real functions, the prototype asks a large
language model — served via the free Groq API (OpenAI-compatible,
default model `openai/gpt-oss-20b`) — to write pytest unit tests for
each function, then automatically evaluates the generated tests
against the real function behaviour to measure **correctness rate**
and **hallucination rate**.

## Project structure

```
phase1_project/
├── functions/
│   └── target_functions.py     # 20 real HumanEval functions (the "code under test")
├── reference_tests/
│   └── test_reference.py       # Official HumanEval ground-truth tests (adapted)
├── generated_tests/            # AI-generated tests (produced by src/generate_tests.py)
├── src/
│   ├── llm_client.py           # Groq API wrapper
│   ├── generate_tests.py       # Extracts functions, requests AI-written tests
│   ├── evaluate.py             # Runs generated tests, computes metrics, logs hallucinations
│   └── main.py                 # Orchestrates the full pipeline
├── results/                    # early_results.json / early_results.md (produced by evaluate.py)
├── dataset_docs/
│   └── dataset_description.md
├── requirements.txt
└── README.md
```

## How to run

```bash
pip install -r requirements.txt

# Required for this dataset (no offline mock mode available - see
# dataset_docs/dataset_description.md).
# Get a free key at https://console.groq.com -> Settings -> API Keys
export GROQ_API_KEY="your-key-here"      # PowerShell: $env:GROQ_API_KEY="your-key-here"

python3 src/main.py
```

This runs `src/generate_tests.py` (writes 20 AI-generated test files
into `generated_tests/`) followed by `src/evaluate.py` (runs them all
with pytest against the real functions and writes
`results/early_results.json` / `results/early_results.md`).

**Security note:** never commit a real `GROQ_API_KEY` to Git or paste
it into a shared document/chat. If a key is ever exposed, revoke it
immediately from the Groq console and generate a new one.

## AI tools used (disclosure)

- **A Groq-hosted open-weight model (default: `openai/gpt-oss-20b`)**
  — used as the model-under-study (the system generating the unit
  tests being evaluated), accessed through the `groq` Python SDK /
  chat completions API.
- **Claude (Anthropic, Claude Sonnet)** — used as a coding and writing
  assistant to help scaffold the prototype code and the written report
  for this submission, as declared per the course's AI-tool disclosure
  requirement. It was not used to generate any of the unit tests being
  evaluated. All experimental results (pass/fail counts, correctness
  rate, hallucination rate) reported here must be produced by actually
  executing this code with a real `GROQ_API_KEY`, not fabricated.

## Metrics produced

See `results/early_results.md` after running `src/main.py` for the
current run's numbers.

---

## Phase 2 additions

Phase 2 adds a FastAPI service, a statistical multi-run evaluation
protocol, an optional multi-agent validator/refiner, and a Streamlit
dashboard — see `Phase2_Research_Report.docx` for full details and
motivation (in particular, why single-run reporting was replaced with
a repeated-run statistical protocol).

### 1. Multi-run statistical evaluation (required before final submission)

```bash
export GROQ_API_KEY="your-key-here"
python src/multi_run.py --runs 10
```

Produces `results/multi_run_summary.md` / `.json` with mean, standard
deviation, min/max, an approximate 95% confidence interval, and a
per-function volatility breakdown across N independent live runs.

### 2. FastAPI service

```bash
uvicorn src.api:app --reload --port 8000
```

Interactive docs: http://127.0.0.1:8000/docs
Endpoints: `GET /health`, `POST /generate-test`, `POST /run-pipeline`,
`GET /results/latest`, `GET /results/multi-run`.

### 3. Multi-agent validator/refiner (optional, +1% bonus)

```bash
python src/generate_tests.py         # (re)generate AI tests
python src/evaluate_validator.py     # validator vs. real pytest ground truth
```

Produces `results/validator_evaluation.md` / `.json` with precision,
recall, F1, and accuracy for the validator agent as a hallucination
detector, plus a per-function confusion breakdown. Implemented as a
two-node LangGraph workflow (`src/validator_agent.py`): validate then
conditionally refine.

### 4. Dashboard

```bash
streamlit run dashboard/app.py
```

Visualizes the latest single run, the multi-run distribution, and the
validator agent's confusion matrix.
