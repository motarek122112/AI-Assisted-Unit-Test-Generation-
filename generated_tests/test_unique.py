import pytest
from functions.target_functions import unique

def test_normal_behavior():
    assert unique([5, 3, 5, 2, 3, 3, 9, 0, 123]) == [0, 2, 3, 5, 9, 123]

def test_empty_list():
    assert unique([]) == []

def test_all_duplicates():
    assert unique([7, 7, 7, 7]) == [7]

def test_invalid_input_none():
    with pytest.raises(TypeError):
        unique(None)
