import pytest
from functions.target_functions import next_smallest

def test_next_smallest_normal_order():
    assert next_smallest([1, 2, 3, 4, 5]) == 2

def test_next_smallest_unsorted_and_duplicates():
    assert next_smallest([5, 1, 4, 3, 2]) == 2
    assert next_smallest([1, 1, 2, 2, 3]) == 2

def test_next_smallest_edge_cases():
    assert next_smallest([]) is None
    assert next_smallest([1, 1]) is None
    assert next_smallest([42]) is None
    assert next_smallest([3, 3, 3, 3]) is None
    assert next_smallest([5, 5, 4, 4, 3, 3]) == 4
