import pytest
from functions.target_functions import triangle_area

def test_triangle_area_normal():
    assert triangle_area(5, 3) == 7.5

def test_triangle_area_zero_side():
    assert triangle_area(0, 10) == 0.0

def test_triangle_area_negative_height():
    assert triangle_area(4, -2) == -4.0

def test_triangle_area_float_inputs():
    assert triangle_area(2.5, 4.0) == 5.0

def test_triangle_area_large_numbers():
    assert triangle_area(1e6, 2e6) == 1e12
