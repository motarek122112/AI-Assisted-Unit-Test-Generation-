import pytest
from functions.target_functions import find_max

def test_normal_behavior_single_max():
    words = ["name", "of", "string"]
    assert find_max(words) == "string"

def test_tie_lexicographical_order():
    words = ["name", "enam", "game"]
    # "enam" and "name" have 4 unique chars, "game" has 3
    # lexicographically "enam" < "name"
    assert find_max(words) == "enam"

def test_empty_list_raises_index_error():
    with pytest.raises(IndexError):
        find_max([])
