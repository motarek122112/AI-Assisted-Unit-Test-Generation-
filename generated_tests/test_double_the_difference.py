import pytest
from functions.target_functions import double_the_difference

def test_normal_behavior():
    assert double_the_difference([1, 3, 2, 0]) == 10
    assert double_the_difference([-1, -2, 0]) == 0
    assert double_the_difference([9, -2]) == 81
    assert double_the_difference([0]) == 0

def test_edge_case_empty_list():
    assert double_the_difference([]) == 0

def test_ignore_non_integer_and_negative():
    assert double_the_difference([1.5, -3, 5, 7.0, 8]) == 5**2 + 7**2
    assert double_the_difference([2, 4, 6]) == 0
    assert double_the_difference([-5, -7, -9]) == 0
