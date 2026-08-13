"""
dashboard/app.py

Phase 2 — Dashboard / Visualization (optional integration task).

A minimal Streamlit dashboard that visualizes:
  - the latest single-run evaluation metrics (results/early_results.json)
  - multi-run statistics with variance/CI (results/multi_run_summary.json)
  - per-function hallucination volatility
  - the validator agent's precision/recall/F1 (results/validator_evaluation.json)
  - the raw hallucination log for the latest run

Run:
    streamlit run dashboard/app.py
"""

import json
from pathlib import Path

import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parent.parent
RESULTS_DIR = ROOT / "results"

st.set_page_config(
    page_title="AI Unit Test Generation — Evaluation Dashboard",
    layout="wide",
)

st.title("AI-Assisted Unit Test Generation — Evaluation Dashboard")
st.caption(
    "SW 403 Phase 2 — live view of correctness rate, hallucination rate, "
    "run-to-run variance, and validator-agent performance."
)


def load_json(path: Path):
    if not path.exists():
        return None
    return json.loads(path.read_text(encoding="utf-8"))


# ---------------------------------------------------------------------------
# Latest single run
# ---------------------------------------------------------------------------
st.header("Latest single run")
latest = load_json(RESULTS_DIR / "early_results.json")

if latest is None:
    st.info(
        "No results yet. Run `python src/main.py` (or POST /run-pipeline "
        "on the API) to produce results/early_results.json."
    )
else:
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total tests", latest["total_generated_tests"])
    c2.metric("Correctness rate", f"{latest['correctness_rate_percent']}%")
    c3.metric("Hallucination rate", f"{latest['hallucination_rate_percent']}%")
    c4.metric("Malformed generations", latest["malformed_generations"])

    st.subheader("Hallucination log")
    if latest["hallucinations"]:
        df = pd.DataFrame(latest["hallucinations"])
        st.dataframe(df, use_container_width=True)
    else:
        st.success("No hallucinations recorded in this run.")


# ---------------------------------------------------------------------------
# Multi-run statistics
# ---------------------------------------------------------------------------
st.header("Multi-run statistics (reproducibility / variance)")
agg = load_json(RESULTS_DIR / "multi_run_summary.json")

if agg is None:
    st.info(
        "No multi-run results yet. Run "
        "`python src/multi_run.py --runs 10` to produce "
        "results/multi_run_summary.json."
    )
else:
    c1, c2, c3 = st.columns(3)
    c1.metric(
        "Mean correctness",
        f"{agg['correctness_rate']['mean']}%",
        f"± {agg['correctness_rate']['stdev']}",
    )
    c2.metric("Min correctness", f"{agg['correctness_rate']['min']}%")
    c3.metric("Max correctness", f"{agg['correctness_rate']['max']}%")

    st.write(
        f"Approx. 95% CI of the mean correctness rate: "
        f"**[{agg['correctness_rate']['ci_95'][0]}%, "
        f"{agg['correctness_rate']['ci_95'][1]}%]** "
        f"across **{agg['n_runs']}** independent live runs."
    )

    chart_df = pd.DataFrame(
        {
            "run": list(range(1, len(agg["correctness_rate"]["all_values"]) + 1)),
            "correctness_rate_percent": agg["correctness_rate"]["all_values"],
            "hallucination_rate_percent": agg["hallucination_rate"]["all_values"],
        }
    ).set_index("run")
    st.line_chart(chart_df)

    st.subheader("Per-function volatility")
    if agg["per_function_volatility"]:
        vol_df = pd.DataFrame(agg["per_function_volatility"])
        st.bar_chart(vol_df.set_index("function")["failure_rate_percent"])
        st.dataframe(vol_df, use_container_width=True)
    else:
        st.success("Every function was hallucination-free across all runs.")


# ---------------------------------------------------------------------------
# Validator agent performance
# ---------------------------------------------------------------------------
st.header("Validator agent (multi-agent workflow) performance")
validator = load_json(RESULTS_DIR / "validator_evaluation.json")

if validator is None:
    st.info(
        "No validator evaluation yet. Run "
        "`python src/evaluate_validator.py` to produce "
        "results/validator_evaluation.json."
    )
else:
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Precision", validator["precision"])
    c2.metric("Recall", validator["recall"])
    c3.metric("F1", validator["f1"])
    c4.metric("Accuracy", validator["accuracy"])

    cm = validator["confusion_matrix"]
    st.write(
        f"Confusion matrix — TP: {cm['tp']}, FP: {cm['fp']}, "
        f"FN: {cm['fn']}, TN: {cm['tn']} (N={validator['n_functions']} functions)"
    )
    st.dataframe(
        pd.DataFrame(validator["per_function"]).T, use_container_width=True
    )
