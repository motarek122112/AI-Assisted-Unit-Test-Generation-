import pytest
from functions.target_functions import find_max

def test_normal_behavior_multiple_words():
    words = ["name", "of", "string"]
    assert find_max(words) == "string"

def test_tie_breaker_lexicographical_order():
    words = ["name", "enam", "game"]
    # All have 4 unique letters, "enam" is lexicographically smallest
    assert find_max(words) == "enam"

def test_single_word_returns_itself():
    words = ["unique"]
    assert find_max(words) == "unique"

def test_longest_unique_characters():
    words = ["aaaaaaa", "bb", "cc"]
    # "aaaaaaa" has 1 unique char, others have 2, so "bb" should be returned
    assert find_max(words) == "bb"

def test_empty_string_in_list():
    words = ["", "a", "ab"]
    # "" has 0 unique chars, "a" has 1, "ab" has 2 -> "ab" should be returned
    assert find_max(words) == "ab"
