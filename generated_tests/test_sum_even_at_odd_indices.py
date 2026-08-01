import pytest
from functions.target_functions import sum_even_at_odd_indices

def test_normal_behavior():
    assert sum_even_at_odd_indices([4, 2, 6, 7]) == 2
    assert sum_even_at_odd_indices([1, 4, 3, 8, 5, 10]) == 22

def test_no_even_at_odd_indices():
    assert sum_even_at_odd_indices([1, 3, 5, 7]) == 0
    assert sum_even_at_odd_indices([2, 1, 4, 3]) == 0

def test_single_element_list():
    assert sum_even_at_odd_indices([10]) == 0
    assert sum_even_at_odd_indices([1]) == 0

def test_invalid_input_type():
    with pytest.raises(TypeError):
        sum_even_at_odd_indices("not a list")
    with pytest.raises(TypeError):
        sum_even_at_odd_indices(123)
