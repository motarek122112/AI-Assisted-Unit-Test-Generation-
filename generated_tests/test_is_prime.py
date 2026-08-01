import pytest
from functions.target_functions import is_prime

def test_normal_primes_and_composites():
    assert is_prime(101) is True
    assert is_prime(11) is True
    assert is_prime(13441) is True
    assert is_prime(6) is False
    assert is_prime(4) is False

def test_edge_case_smallest_prime():
    assert is_prime(2) is True

def test_invalid_input_negative_and_one():
    assert is_prime(-5) is False
    assert is_prime(1) is False
