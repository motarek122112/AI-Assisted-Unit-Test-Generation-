import pytest
from functions.target_functions import is_prime

def test_prime_and_composite():
    assert is_prime(101) is True
    assert is_prime(6) is False

def test_edge_case_one():
    assert is_prime(1) is False

def test_negative_input():
    assert is_prime(-10) is False
