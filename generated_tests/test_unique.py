import pytest
from functions.target_functions import unique

def test_unique_normal_behavior():
    data = [5, 3, 5, 2, 3, 3, 9, 0, 123]
    assert unique(data) == [0, 2, 3, 5, 9, 123]

def test_unique_empty_list():
    assert unique([]) == []

def test_unique_all_duplicates():
    data = [7, 7, 7, 7]
    assert unique(data) == [7]

def test_unique_invalid_input_type():
    with pytest.raises(TypeError):
        unique(None)
