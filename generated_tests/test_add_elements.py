import pytest
from functions.target_functions import add_elements

def test_normal_behavior():
    arr = [111, 21, 3, 4000, 5, 6, 7, 8, 9]
    k = 4
    assert add_elements(arr, k) == 24  # 21 + 3

def test_edge_case_single_element():
    arr = [12, 34, 56]
    k = 1
    assert add_elements(arr, k) == 12  # only first element considered

def test_all_two_digit_elements():
    arr = [10, 99, 5, 7, 8]
    k = 5
    assert add_elements(arr, k) == 129  # 10 + 99 + 5 + 7 + 8
