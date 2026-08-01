import pytest
from functions.target_functions import truncate_number

def test_truncate_number_normal():
    assert truncate_number(3.5) == 0.5
    assert truncate_number(10.123) == 0.123
    assert truncate_number(0.9999) == 0.9999

def test_truncate_number_integer_edge():
    assert truncate_number(7.0) == 0.0
    assert truncate_number(0.0) == 0.0

def test_truncate_number_invalid_input():
    with pytest.raises(TypeError):
        truncate_number("not a number")
    with pytest.raises(TypeError):
        truncate_number(None)
