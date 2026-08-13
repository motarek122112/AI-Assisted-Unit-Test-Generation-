import pytest
from functions.target_functions import sum_even_at_odd_indices

def test_normal_behavior():
    assert sum_even_at_odd_indices([4, 2, 6, 7]) == 2
    assert sum_even_at_odd_indices([1, 4, 3, 8, 5, 10]) == 22

def test_edge_case_single_element():
    assert sum_even_at_odd_indices([2]) == 0
    assert sum_even_at_odd_indices([1]) == 0

def test_negative_and_zero_values():
    assert sum_even_at_odd_indices([0, -2, 3, -4, 5, 6]) == 4
    assert sum_even_at_odd_indices([-1, -2, -3, -4]) == -2

def test_invalid_input_type():
    with pytest.raises(TypeError):
        sum_even_at_odd_indices("not a list")
    with pytest.raises(TypeError):
        sum_even_at_odd_indices(123)
