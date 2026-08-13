import pytest
from functions.target_functions import encode

def test_normal_behavior():
    assert encode('test') == 'TGST'
    assert encode('This is a message') == 'tHKS KS C MGSSCGG'

def test_edge_case_empty_string():
    assert encode('') == ''

def test_invalid_input_type():
    with pytest.raises(AttributeError):
        encode(123)
