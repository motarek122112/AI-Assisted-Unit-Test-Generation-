import pytest
from functions.target_functions import triangle_area

def test_triangle_area_normal():
    assert triangle_area(5, 3) == 7.5

def test_triangle_area_zero_height():
    assert triangle_area(10, 0) == 0.0

def test_triangle_area_negative_side():
    assert triangle_area(-4, 5) == -10.0

def test_triangle_area_negative_height():
    assert triangle_area(6, -2) == -6.0

def test_triangle_area_both_negative():
    assert triangle_area(-3, -4) == 6.0
