# Dataset Description (v2 — Real Public Benchmark Data)

## Source
Dataset version: HumanEval subset (20 functions).
This dataset uses **20 real functions drawn from HumanEval**
(Chen et al., "Evaluating Large Language Models Trained on Code,"
arXiv:2107.03374, 2021), the standard benchmark OpenAI released for
measuring functional correctness of LLM-generated code. HumanEval is
released by OpenAI under the **MIT License**
(https://github.com/openai/human-eval), which permits reuse, so no
licensing concerns apply to including these functions and their
official tests in this project.

Each function in `functions/target_functions.py` is the **official
canonical solution** for its HumanEval task, reproduced exactly as
published (two functions were renamed — `HumanEval/121` from
`solution` to `sum_odd_at_even_indices`, and `HumanEval/85` from `add`
to `sum_even_at_odd_indices` — purely to avoid a name collision with
`HumanEval/53`'s `add`, since two different HumanEval tasks happen to
reuse generic names; the function logic itself is untouched).

## Why HumanEval instead of a hand-authored set (this project's Phase 1 evolution)

Phase 1 began with a small, hand-authored set of 10 functions so that
ground truth was fully controlled and independently verified before
any AI-generated test was judged. Having validated the pipeline on
that controlled set, the dataset was then upgraded, still within
Phase 1, to this larger, real, third-party benchmark to test whether
the same pipeline and findings generalize beyond functions the authors
wrote themselves. This also answers a natural review question head-on
("why not just use HumanEval?") by actually incorporating it, rather
than deferring it to Phase 2.

## Composition (N = 20)

| Category | Functions | Count |
|---|---|---|
| Arithmetic | `add`, `truncate_number`, `greatest_common_divisor`, `triangle_area`, `multiply`, `sum_to_n` | 6 |
| Recursion / Number Theory | `is_prime`, `fib` | 2 |
| String Processing | `strlen`, `is_palindrome`, `flip_case`, `encode`, `anti_shuffle` | 5 |
| List / Array Processing | `add_elements`, `double_the_difference`, `next_smallest`, `unique`, `sum_odd_at_even_indices`, `sum_even_at_odd_indices`, `find_max` | 7 |

Functions were selected to (a) be short and self-contained (no
external dependencies beyond the Python standard library), (b) span
the same style of introductory-CS categories used in the Phase 1
pilot (arithmetic, recursion, strings, lists/sorting) so results are
comparable, and (c) include some more intricate list-comprehension and
string-manipulation logic than the pilot set, to stress-test the LLM
on more realistic function bodies.

## Ground truth

`reference_tests/test_reference.py` contains, for every function, the
**official HumanEval held-out test assertions** (the `check(candidate)`
function shipped with each task), mechanically adapted to call the
target function directly instead of a generic `candidate` parameter.
Two tests (`add`, `double_the_difference`) needed minor manual repair
because their original assertions referenced loop/fuzzing variables
(`x`, `y`, `lst`, `odd_sum`) defined inside the original `check()`
function body; these were replaced with equivalent fixed assertions
that preserve the same test intent. All 20 reference tests pass
(`pytest reference_tests/ -q` → 20 passed), confirming the dataset's
ground truth is correct before any AI-generated test is evaluated
against it.

## Licensing

HumanEval (prompts, canonical solutions, and test assertions) is
released by OpenAI under the MIT License. Reproducing a subset of it
here, with attribution, is permitted under that license.

## Mock mode note

The offline mock-mode completions used in Phase 1's original pilot
(Section VI-B of the report) were written for the original 10
hand-authored functions and are not compatible with this expanded
20-function dataset (different function names/signatures). Running
this dataset therefore requires a live `GROQ_API_KEY` (see
README.md); `src/llm_client.py` raises a clear error explaining this
if no key is set.
