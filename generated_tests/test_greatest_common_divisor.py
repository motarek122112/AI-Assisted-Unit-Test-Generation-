import pytest
from functions.target_functions import greatest_common_divisor

def test_gcd_normal():
    assert greatest_common_divisor(25, 15) == 5
    assert greatest_common_divisor(48, 18) == 6
    assert greatest_common_divisor(101, 103) == 1

def test_gcd_with_zero():
    assert greatest_common_divisor(0, 5) == 5
    assert greatest_common_divisor(7, 0) == 7

def test_gcd_both_zero():
    assert greatest_common_divisor(0, 0) == 0
