import pytest
from functions.target_functions import multiply

def test_normal_behavior():
    assert multiply(148, 412) == 16
    assert multiply(19, 28) == 72
    assert multiply(14, -15) == 20

def test_edge_case_zero_unit_digit():
    assert multiply(2020, 1851) == 0
    assert multiply(0, 123) == 0
    assert multiply(123, 0) == 0

def test_negative_numbers():
    assert multiply(-7, -3) == 21
    assert multiply(-8, 5) == 40
    assert multiply(9, -6) == 54
