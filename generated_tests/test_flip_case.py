import pytest
from functions.target_functions import flip_case

def test_normal_behavior():
    assert flip_case('Hello') == 'hELLO'
    assert flip_case('Python3') == 'pYTHON3'
    assert flip_case('123') == '123'

def test_edge_case_empty_string():
    assert flip_case('') == ''

def test_invalid_input_type():
    with pytest.raises(AttributeError):
        flip_case(123)
