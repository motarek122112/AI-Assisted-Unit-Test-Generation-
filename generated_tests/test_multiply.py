import pytest
from functions.target_functions import multiply

def test_normal_positive_numbers():
    assert multiply(148, 412) == 16
    assert multiply(19, 28) == 72

def test_negative_and_zero():
    assert multiply(14, -15) == 20
    assert multiply(2020, 1851) == 0

def test_single_digit_inputs():
    assert multiply(7, 3) == 21
    assert multiply(-9, 8) == 72
    assert multiply(0, 5) == 0
    assert multiply(5, 0) == 0
    assert multiply(0, 0) == 0
