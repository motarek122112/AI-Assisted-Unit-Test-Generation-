import pytest
from functions.target_functions import next_smallest

def test_normal_ordered_list():
    assert next_smallest([1, 2, 3, 4, 5]) == 2

def test_normal_unordered_list():
    assert next_smallest([5, 1, 4, 3, 2]) == 2

def test_edge_empty_list():
    assert next_smallest([]) is None

def test_edge_single_duplicate():
    assert next_smallest([1, 1]) is None

def test_edge_two_distinct():
    assert next_smallest([10, 5]) == 10
