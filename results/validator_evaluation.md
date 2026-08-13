# Validator Agent Evaluation

- **Precision:** 1.0
- **Recall:** 0.125
- **F1:** 0.222
- **Accuracy:** 0.65
- **Confusion matrix:** TP=1, FP=0, FN=7, TN=12 (N=20 functions)

## Per-function predictions

| Function | Predicted | Actual | Confidence |
|---|---|---|---|
| add | False | False | 0.98 |
| add_elements | False | True | 0.99 |
| anti_shuffle | False | True | 0.9 |
| double_the_difference | False | True | 0.0 |
| encode | False | False | 0.0 |
| fib | False | False | 0.99 |
| find_max | False | True | 0.0 |
| flip_case | False | False | 0.99 |
| greatest_common_divisor | False | False | 1.0 |
| is_palindrome | False | False | 0.98 |
| is_prime | False | False | 0.99 |
| multiply | False | True | 0.0 |
| next_smallest | False | False | 1.0 |
| strlen | False | False | 0.99 |
| sum_even_at_odd_indices | False | True | 0.0 |
| sum_odd_at_even_indices | True | True | 0.95 |
| sum_to_n | False | False | 0.99 |
| triangle_area | False | False | 0.99 |
| truncate_number | False | True | 0.99 |
| unique | False | False | 0.99 |
