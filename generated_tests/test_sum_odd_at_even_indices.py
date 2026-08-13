import pytest
from functions.target_functions import sum_odd_at_even_indices

def test_normal_behavior_multiple_elements():
    assert sum_odd_at_even_indices([5, 8, 7, 1]) == 12
    assert sum_odd_at_even_indices([3, 3, 3, 3, 3]) == 9
    assert sum_odd_at_even_indices([30, 13, 24, 321]) == 0

def test_edge_case_single_element():
    assert sum_odd_at_even_indices([7]) == 7
    assert sum_odd_at_even_indices([4]) == 0

def test_edge_case_no_odd_at_even_indices():
    assert sum_odd_at_even_indices([2, 4, 6, 8]) == 0
    assert sum_odd_at_even_indices([1, 2, 3, 4, 5]) == 6  # 1 + 3 + 5 at indices 0,2,4
