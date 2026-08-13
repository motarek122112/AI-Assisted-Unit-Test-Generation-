import pytest
from functions.target_functions import is_palindrome

def test_empty_string_is_palindrome():
    assert is_palindrome('') is True

def test_simple_palindrome():
    assert is_palindrome('racecar') is True

def test_non_palindrome():
    assert is_palindrome('hello') is False
