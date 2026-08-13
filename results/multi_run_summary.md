# Multi-Run Evaluation Summary

Number of independent live Groq runs: **3**

## Correctness rate
- Mean: **89.8%**
- Std. dev.: 2.12
- Min: 87.5%  |  Max: 91.7%
- Approx. 95% CI of the mean: [87.4%, 92.2%]
- All values: [91.7, 90.1, 87.5]

## Hallucination rate
- Mean: **10.2%**
- Std. dev.: 2.12
- Min: 8.3%  |  Max: 12.5%
- All values: [8.3, 9.9, 12.5]

## Per-function volatility (share of runs where this function's generated test(s) hallucinated)

| Function | Runs with hallucination | Failure rate |
|---|---|---|
| truncate_number | 3/3 | 100.0% |
| anti_shuffle | 3/3 | 100.0% |
| double_the_difference | 3/3 | 100.0% |
| add_elements | 3/3 | 100.0% |
| greatest_common_divisor | 3/3 | 100.0% |
| sum_odd_at_even_indices | 3/3 | 100.0% |
| find_max | 2/3 | 66.7% |
| sum_even_at_odd_indices | 1/3 | 33.3% |
| multiply | 1/3 | 33.3% |
