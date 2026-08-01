import pytest

from functions.target_functions import fib


def test_fib_basic():
    assert fib(0) == 0
    assert fib(1) == 1
    assert fib(2) == 1
    assert fib(5) == 5
    assert fib(10) == 55


def test_fib_small_numbers():
    expected = [
        0,
        1,
        1,
        2,
        3,
        5,
        8,
        13,
        21,
        34,
        55,
        89,
        144,
        233,
        377,
        610,
    ]

    for n, value in enumerate(expected):
        assert fib(n) == value


def test_fib_recurrence_relation():
    for n in range(2, 15):
        assert fib(n) == fib(n - 1) + fib(n - 2)


def test_fib_non_negative_results():
    for n in range(0, 15):
        assert fib(n) >= 0


def test_fib_negative_input():
    with pytest.raises(RecursionError):
        fib(-1)