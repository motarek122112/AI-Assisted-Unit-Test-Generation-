import pytest
from functions.target_functions import greatest_common_divisor

def test_gcd_normal_cases():
    assert greatest_common_divisor(3, 5) == 1
    assert greatest_common_divisor(25, 15) == 5
    assert greatest_common_divisor(48, 180) == 12

def test_gcd_with_zero():
    assert greatest_common_divisor(0, 7) == 7
    assert greatest_common_divisor(9, 0) == 9
    assert greatest_common_divisor(0, 0) == 0

def test_gcd_negative_inputs():
    assert greatest_common_divisor(-12, 18) == 6
    assert greatest_common_divisor(14, -28) == 14
    assert greatest_common_divisor(-9, -27) == 9
