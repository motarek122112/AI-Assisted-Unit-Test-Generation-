import pytest
from functions.target_functions import anti_shuffle

def test_normal_behavior_single_word():
    assert anti_shuffle('hello') == 'ehllo'

def test_normal_behavior_multiple_words_and_punctuation():
    assert anti_shuffle('Hello World!!!') == 'Hello !!!Wdlor'

def test_edge_case_multiple_consecutive_spaces():
    assert anti_shuffle('a  b') == 'a  b'  # 'a' and 'b' remain unchanged, spaces preserved

def test_invalid_input_none_raises_type_error():
    with pytest.raises(TypeError):
        anti_shuffle(None)
