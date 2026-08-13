import pytest
from functions.target_functions import truncate_number

def test_normal_behavior():
    assert truncate_number(3.5) == 0.5
    assert truncate_number(10.123) == 0.123
    assert truncate_number(0.9999) == 0.9999

def test_edge_case_integer_input():
    assert truncate_number(7.0) == 0.0
    assert truncate_number(0.0) == 0.0

def test_invalid_input_type():
    with pytest.raises(TypeError):
        truncate_number("not a number")
    with pytest.raises(TypeError):
        truncate_number(None)
