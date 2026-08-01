"""
test_reference.py

Ground-truth ("gold standard") unit tests for every function in
functions/target_functions.py, derived directly from HumanEval's
official held-out test assertions (Chen et al., 2021), adapted to call
the target function directly instead of a generic "candidate" callable.
These are used as the correctness baseline against which AI-generated
tests are compared (see src/evaluate.py).
"""

import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "functions"))

from target_functions import (
    add,
    truncate_number,
    greatest_common_divisor,
    triangle_area,
    multiply,
    sum_to_n,
    is_prime,
    fib,
    strlen,
    is_palindrome,
    flip_case,
    encode,
    anti_shuffle,
    add_elements,
    double_the_difference,
    next_smallest,
    unique,
    sum_odd_at_even_indices,
    sum_even_at_odd_indices,
    find_max,
)


def test_add():
    assert add(0, 1) == 1
    assert add(1, 0) == 1
    assert add(2, 3) == 5
    assert add(5, 7) == 12
    assert add(7, 5) == 12
    assert add(123, 877) == 1000
    assert add(-5, 5) == 0


def test_truncate_number():
    assert truncate_number(3.5) == 0.5


def test_greatest_common_divisor():
    assert greatest_common_divisor(3, 7) == 1
    assert greatest_common_divisor(10, 15) == 5
    assert greatest_common_divisor(49, 14) == 7
    assert greatest_common_divisor(144, 60) == 12


def test_triangle_area():
    assert triangle_area(5, 3) == 7.5
    assert triangle_area(2, 2) == 2.0
    assert triangle_area(10, 8) == 40.0


def test_multiply():
    assert multiply(148, 412) == 16, "First test error: " + str(multiply(148, 412))
    assert multiply(19, 28) == 72, "Second test error: " + str(multiply(19, 28))
    assert multiply(2020, 1851) == 0, "Third test error: " + str(multiply(2020, 1851))
    assert multiply(14,-15) == 20, "Fourth test error: " + str(multiply(14,-15))
    assert multiply(76, 67) == 42, "Fifth test error: " + str(multiply(76, 67))
    assert multiply(17, 27) == 49, "Sixth test error: " + str(multiply(17, 27))
    assert multiply(0, 1) == 0, "1st edge test error: " + str(multiply(0, 1))
    assert multiply(0, 0) == 0, "2nd edge test error: " + str(multiply(0, 0))


def test_sum_to_n():
    assert sum_to_n(1) == 1
    assert sum_to_n(6) == 21
    assert sum_to_n(11) == 66
    assert sum_to_n(30) == 465
    assert sum_to_n(100) == 5050


def test_is_prime():
    assert is_prime(6) == False
    assert is_prime(101) == True
    assert is_prime(11) == True
    assert is_prime(13441) == True
    assert is_prime(61) == True
    assert is_prime(4) == False
    assert is_prime(1) == False
    assert is_prime(5) == True
    assert is_prime(11) == True
    assert is_prime(17) == True
    assert is_prime(5 * 17) == False
    assert is_prime(11 * 7) == False
    assert is_prime(13441 * 19) == False


def test_fib():
    assert fib(10) == 55
    assert fib(1) == 1
    assert fib(8) == 21
    assert fib(11) == 89
    assert fib(12) == 144


def test_strlen():
    assert strlen('') == 0
    assert strlen('x') == 1
    assert strlen('asdasnakj') == 9


def test_is_palindrome():
    assert is_palindrome('') == True
    assert is_palindrome('aba') == True
    assert is_palindrome('aaaaa') == True
    assert is_palindrome('zbcd') == False
    assert is_palindrome('xywyx') == True
    assert is_palindrome('xywyz') == False
    assert is_palindrome('xywzx') == False


def test_flip_case():
    assert flip_case('') == ''
    assert flip_case('Hello!') == 'hELLO!'
    assert flip_case('These violent delights have violent ends') == 'tHESE VIOLENT DELIGHTS HAVE VIOLENT ENDS'


def test_encode():
    assert encode('TEST') == 'tgst', "This prints if this assert fails 1 (good for debugging!)"
    assert encode('Mudasir') == 'mWDCSKR', "This prints if this assert fails 2 (good for debugging!)"
    assert encode('YES') == 'ygs', "This prints if this assert fails 3 (good for debugging!)"
    assert encode('This is a message') == 'tHKS KS C MGSSCGG', "This prints if this assert fails 2 (also good for debugging!)"
    assert encode("I DoNt KnOw WhAt tO WrItE") == 'k dQnT kNqW wHcT Tq wRkTg', "This prints if this assert fails 2 (also good for debugging!)"


def test_anti_shuffle():
    assert anti_shuffle('Hi') == 'Hi'
    assert anti_shuffle('hello') == 'ehllo'
    assert anti_shuffle('number') == 'bemnru'
    assert anti_shuffle('abcd') == 'abcd'
    assert anti_shuffle('Hello World!!!') == 'Hello !!!Wdlor'
    assert anti_shuffle('') == ''
    assert anti_shuffle('Hi. My name is Mister Robot. How are you?') == '.Hi My aemn is Meirst .Rboot How aer ?ouy'


def test_add_elements():
    assert add_elements([1,-2,-3,41,57,76,87,88,99], 3) == -4
    assert add_elements([111,121,3,4000,5,6], 2) == 0
    assert add_elements([11,21,3,90,5,6,7,8,9], 4) == 125
    assert add_elements([111,21,3,4000,5,6,7,8,9], 4) == 24, "This prints if this assert fails 1 (good for debugging!)"
    assert add_elements([1], 1) == 1, "This prints if this assert fails 2 (also good for debugging!)"


def test_double_the_difference():
    assert double_the_difference([]) == 0
    assert double_the_difference([5, 4]) == 25
    assert double_the_difference([0.1, 0.2, 0.3]) == 0
    assert double_the_difference([-10, -20, -30]) == 0
    assert double_the_difference([-1, -2, 8]) == 0
    assert double_the_difference([0.2, 3, 5]) == 34
    lst = list(range(-99, 100, 2))
    odd_sum = sum([i**2 for i in lst if i % 2 != 0 and i > 0])
    assert double_the_difference(lst) == odd_sum


def test_next_smallest():
    assert next_smallest([1, 2, 3, 4, 5]) == 2
    assert next_smallest([5, 1, 4, 3, 2]) == 2
    assert next_smallest([]) == None
    assert next_smallest([1, 1]) == None
    assert next_smallest([1,1,1,1,0]) == 1
    assert next_smallest([1, 0**0]) == None
    assert next_smallest([-35, 34, 12, -45]) == -35


def test_unique():
    assert unique([5, 3, 5, 2, 3, 3, 9, 0, 123]) == [0, 2, 3, 5, 9, 123]


def test_sum_odd_at_even_indices():
    assert sum_odd_at_even_indices([5, 8, 7, 1])    == 12
    assert sum_odd_at_even_indices([3, 3, 3, 3, 3]) == 9
    assert sum_odd_at_even_indices([30, 13, 24, 321]) == 0
    assert sum_odd_at_even_indices([5, 9]) == 5
    assert sum_odd_at_even_indices([2, 4, 8]) == 0
    assert sum_odd_at_even_indices([30, 13, 23, 32]) == 23
    assert sum_odd_at_even_indices([3, 13, 2, 9]) == 3


def test_sum_even_at_odd_indices():
    assert sum_even_at_odd_indices([4, 88]) == 88
    assert sum_even_at_odd_indices([4, 5, 6, 7, 2, 122]) == 122
    assert sum_even_at_odd_indices([4, 0, 6, 7]) == 0
    assert sum_even_at_odd_indices([4, 4, 6, 8]) == 12


def test_find_max():

    # Check some simple cases
    assert (find_max(["name", "of", "string"]) == "string"), "t1"
    assert (find_max(["name", "enam", "game"]) == "enam"), 't2'
    assert (find_max(["aaaaaaa", "bb", "cc"]) == "aaaaaaa"), 't3'
    assert (find_max(["abc", "cba"]) == "abc"), 't4'
    assert (find_max(["play", "this", "game", "of","footbott"]) == "footbott"), 't5'
    assert (find_max(["we", "are", "gonna", "rock"]) == "gonna"), 't6'
    assert (find_max(["we", "are", "a", "mad", "nation"]) == "nation"), 't7'
    assert (find_max(["this", "is", "a", "prrk"]) == "this"), 't8'

    # Check some edge cases that are easy to work out by hand.
    assert (find_max(["b"]) == "b"), 't9'
    assert (find_max(["play", "play", "play"]) == "play"), 't10'



