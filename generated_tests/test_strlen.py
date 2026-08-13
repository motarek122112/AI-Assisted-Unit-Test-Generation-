import pytest
from functions.target_functions import strlen

def test_strlen_normal():
    assert strlen("hello") == 5
    assert strlen("Python") == 6

def test_strlen_empty():
    assert strlen("") == 0

def test_strlen_whitespace():
    assert strlen("   ") == 3

def test_strlen_invalid_input():
    with pytest.raises(TypeError):
        strlen(None)
