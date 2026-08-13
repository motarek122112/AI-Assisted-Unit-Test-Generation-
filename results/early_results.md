# Early Results — AI-Generated Unit Test Evaluation

- **Total AI-generated test cases:** 72
- **Passed:** 66
- **Failed (assertion-level):** 6
- **Malformed (collection/syntax error):** 0
- **Correctness rate:** 91.7%
- **Hallucination rate:** 8.3%

## Documented Hallucinations / Errors

- **generated_tests/test_anti_shuffle.py::test_invalid_input_none_raises_type_error** _(Semantic (assertion failure))_
  - Reason: Unannotated failure; inspect the runtime message.
  - Runtime/parse message: `E   AttributeError: 'NoneType' object has no attribute 'split'`
- **generated_tests/test_double_the_difference.py::test_mixed_types_and_strings** _(Semantic (assertion failure))_
  - Reason: Unannotated failure; inspect the runtime message.
  - Runtime/parse message: `E   TypeError: '>' not supported between instances of 'str' and 'int'`
- **generated_tests/test_greatest_common_divisor.py::test_gcd_negative_inputs** _(Semantic (assertion failure))_
  - Reason: Unannotated failure; inspect the runtime message.
  - Runtime/parse message: `     +  where -14 = greatest_common_divisor(14, -28)`
- **generated_tests/test_multiply.py::test_negative_numbers** _(Semantic (assertion failure))_
  - Reason: Unannotated failure; inspect the runtime message.
  - Runtime/parse message: `     +  where 10 = multiply(-8, 5)`
- **generated_tests/test_sum_odd_at_even_indices.py::test_edge_case_no_odd_at_even_indices** _(Semantic (assertion failure))_
  - Reason: Unannotated failure; inspect the runtime message.
  - Runtime/parse message: `     +  where 9 = sum_odd_at_even_indices([1, 2, 3, 4, 5])`
- **generated_tests/test_truncate_number.py::test_truncate_number_normal** _(Semantic (assertion failure))_
  - Reason: Unannotated failure; inspect the runtime message.
  - Runtime/parse message: `     +  where 0.12299999999999933 = truncate_number(10.123)`
