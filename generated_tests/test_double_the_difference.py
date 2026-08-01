import pytest
from functions.target_functions import double_the_difference

def test_normal_behavior():
    assert double_the_difference([1, 3, 2, 0]) == 10
    assert double_the_difference([-1, -2, 0]) == 0
    assert double_the_difference([9, -2]) == 81
    assert double_the_difference([0]) == 0

def test_edge_case_empty_list():
    assert double_the_difference([]) == 0

def test_invalid_input_non_integer():
    # Non-integer values are ignored
    assert double_the_difference([1.5, 3.2, 5]) == 25
    assert double_the_difference([2, 4, 6]) == 0
    assert double_the_difference([1, -3, 5.0]) == 1
    assert double_the_difference([1, 3, -5, 7.0]) == 10  # 1^2 + 3^2 + 0 = 10
    assert double_the_difference([1, 3, 5, 7]) == 84  # 1+9+25+49

def test_negative_and_even_numbers():
    assert double_the_difference([-1, -3, 2, 4, 6]) == 0
    assert double_the_difference([1, -2, 3, -4, 5]) == 35  # 1^2 + 3^2 + 5^2 = 35
    assert double_the_difference([8, 10, 12]) == 0
    assert double_the_difference([1, 3, 5, 7, 9]) == 165  # sum of squares of all odds

def test_mixed_types_and_strings():
    # Strings that represent numbers are ignored
    assert double_the_difference([1, "3", 5]) == 26  # 1^2 + 5^2
    assert double_the_difference([1, "three", 5]) == 26
    assert double_the_difference([1, 3, 5, "7"]) == 35  # 1^2 + 3^2 + 5^2
    assert double_the_difference([1, 3, 5, 7.0]) == 35  # 7.0 is float, ignored
    assert double_the_difference([1, 3, 5, 7]) == 84  # all integers
