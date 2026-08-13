import pytest
from functions.target_functions import add

def test_add_normal():
    assert add(2, 3) == 5
    assert add(5, 7) == 12

def test_add_with_zero():
    assert add(0, 0) == 0
    assert add(0, 5) == 5
    assert add(7, 0) == 7

def test_add_invalid_input():
    with pytest.raises(TypeError):
        add("a", 3)
    with pytest.raises(TypeError):
        add(4, None)
