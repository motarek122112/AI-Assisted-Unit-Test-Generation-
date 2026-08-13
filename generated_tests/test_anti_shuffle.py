import pytest
from functions.target_functions import anti_shuffle

def test_normal_behavior_single_word():
    assert anti_shuffle('hello') == 'ehllo'

def test_normal_behavior_multiple_words_and_punctuation():
    assert anti_shuffle('Hello World!!!') == 'Hello !!!Wdlor'

def test_edge_case_multiple_spaces():
    # Preserve spaces; words are sorted individually
    assert anti_shuffle('a  bc') == 'a  bc'

def test_invalid_input_none_raises_type_error():
    with pytest.raises(TypeError):
        anti_shuffle(None)
