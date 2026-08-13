import pytest
from functions.target_functions import add_elements

def test_normal_behavior():
    arr = [111, 21, 3, 4000, 5, 6, 7, 8, 9]
    k = 4
    assert add_elements(arr, k) == 24  # 21 + 3

def test_all_two_digit_elements():
    arr = [10, 99, 5, 42, 7]
    k = 5
    assert add_elements(arr, k) == 163  # 10 + 99 + 5 + 42 + 7

def test_edge_case_single_element():
    arr = [123]
    k = 1
    assert add_elements(arr, k) == 0  # no element with at most two digits

def test_k_equals_length():
    arr = [1, 22, 333, 44, 5555]
    k = len(arr)
    assert add_elements(arr, k) == 47  # 1 + 22 + 44

def test_no_elements_with_two_digits():
    arr = [100, 2000, 30000]
    k = 3
    assert add_elements(arr, k) == 0  # none have at most two digits
