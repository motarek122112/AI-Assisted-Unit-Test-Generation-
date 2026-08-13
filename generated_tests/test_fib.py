import pytest
from functions.target_functions import fib

def test_fib_base_cases():
    assert fib(0) == 0
    assert fib(1) == 1

def test_fib_small_numbers():
    assert fib(2) == 1
    assert fib(3) == 2
    assert fib(4) == 3

def test_fib_medium_number():
    assert fib(10) == 55

def test_fib_larger_number():
    assert fib(15) == 610
