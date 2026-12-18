import pytest

from latin_numerals.latin_words import (LATIN_WORDS_OF_NUMERAL_LETTERS_THAT_SPELL_NO_NUMERAL,
                                        LEMMAS_OF_LATIN_WORDS_SPELLED_LIKE_NUMERALS)
from latin_numerals.spellings import normalized, spells_a_numeral


def test_every_word_spelled_like_a_numeral_spells_one():
    assert [word for word in LEMMAS_OF_LATIN_WORDS_SPELLED_LIKE_NUMERALS
            if not spells_a_numeral(normalized(word))] == []


def test_no_word_that_spells_no_numeral_spells_one():
    assert [word for word in LATIN_WORDS_OF_NUMERAL_LETTERS_THAT_SPELL_NO_NUMERAL
            if spells_a_numeral(normalized(word))] == []


@pytest.mark.parametrize('words', [LEMMAS_OF_LATIN_WORDS_SPELLED_LIKE_NUMERALS,
                                   LATIN_WORDS_OF_NUMERAL_LETTERS_THAT_SPELL_NO_NUMERAL])
def test_every_word_is_in_lowercase_with_v_for_u(words):
    assert [word for word in words if word != word.lower().replace('j', 'i').replace('u', 'v')] == []
