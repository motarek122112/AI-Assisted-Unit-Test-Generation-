import pytest
from functions.target_functions import sum_to_n

def test_sum_to_n_normal():
    assert sum_to_n(10) == 55
    assert sum_to_n(30) == 465
    assert sum_to_n(100) == 5050

def test_sum_to_n_edge_zero():
    assert sum_to_n(0) == 0

def test_sum_to_n_negative():
    assert sum_to_n(-5) == 0
    assert sum_to_n(-1) == 0
    assert sum_to_n(-100) == 0
