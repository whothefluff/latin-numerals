import itertools

import pytest

from latin_numerals.spellings import (normalized, spellings_in_plain_letters, spells_a_numeral,
                                      spells_a_numeral_below_a_hundred, spells_a_numeral_below_a_thousand,
                                      spells_hundreds_of_thousands)

_LONGEST_STRING_OF_PLAIN_LETTERS_TRIED = 6


@pytest.mark.parametrize('spelling', [
    'MMMCMXCIX', 'MMMMDCCCLXXXVIII', 'CDXLIV', 'CMXC', 'DCCCC', 'LXXXX', 'XXXX', 'CCCC',
    'XXXXX', 'MMMMM', 'CCM', 'MCCM', 'XXCII',
    'IIM', 'IIIIM', 'II∞', 'IIIↀ', 'IICIↃ',
    'IↃↃↃ', 'CCIↃↃCCIↃↃ', 'IↃↃↃCCIↃↃ', 'IↃↃCIↃCIↃ', 'IↃCCCC', 'CIↃIↃ',
    'ↁ', 'ↂↂↂ', 'ↇↂↂ', 'ↈ', 'ↅ', 'Xↅ', 'ↆ', 'ↆXX', '∞D', '∞∞∞',
    'ↈↈ', 'ↈI', 'CCCIↃↃↃCCCIↃↃↃ', 'CCCIↃↃↃIↃↃↃ', 'ↈↈↈↈↈↇↂↂↂↂ',
    'ⅯⅭⅯⅩⅭⅠⅩ', 'Ⅻ', 'ⅿⅾⅽⅼⅹⅴⅰ', 'mCmXcIx',
])
def test_a_spelling_of_a_supported_convention_absent_from_the_corpus_spells_a_numeral(spelling):
    assert spells_a_numeral(normalized(spelling))


@pytest.mark.parametrize('spelling', [
    'IIIIII', 'VV', 'LL', 'DD', 'IIV', 'IIIX', 'XXXC', 'IXIX', 'XLX', 'CMC', 'MIM',
    'VX', 'IC', 'IL', 'ID', 'IM', 'XD', 'XM', 'VL', 'LC',
    'VIX', 'IIIDC', 'VCCC',
    'ↈↈↈↈↈↈ', 'CCCIↃↃↃↈ', 'CCIↃↃCCCIↃↃↃ', 'MMMMMM', 'IↃↃↃↃ', 'CIↃↃ', 'Ↄ', 'IƆXX', 'ↅI', '',
])
def test_a_spelling_outside_the_supported_conventions_spells_no_numeral(spelling):
    assert not spells_a_numeral(normalized(spelling))


@pytest.mark.parametrize('spelling, is_below_a_thousand', [
    ('DCCC', True), ('CMXCIX', True), ('M', False), ('∞', False),
])
def test_a_numeral_below_a_thousand(spelling, is_below_a_thousand):
    assert spells_a_numeral_below_a_thousand(normalized(spelling)) == is_below_a_thousand


@pytest.mark.parametrize('spelling, is_below_a_hundred', [
    ('XCIX', True), ('LXXXXVIIII', True), ('C', False), ('IↃ', False),
])
def test_a_numeral_below_a_hundred(spelling, is_below_a_hundred):
    assert spells_a_numeral_below_a_hundred(normalized(spelling)) == is_below_a_hundred


@pytest.mark.parametrize('spelling, is_of_hundreds_of_thousands', [
    ('CCCIↃↃↃ', True), ('ↈↈↈↈↈ', True), ('CCCIↃↃↃCIↃ', False), ('IↃↃↃ', False), ('', False),
])
def test_hundreds_of_thousands_and_nothing_else(spelling, is_of_hundreds_of_thousands):
    assert spells_hundreds_of_thousands(normalized(spelling)) == is_of_hundreds_of_thousands


def test_every_spelling_in_plain_letters_spells_a_numeral():
    assert [spelling for spelling in spellings_in_plain_letters() if not spells_a_numeral(spelling)] == []


def test_the_spellings_in_plain_letters_are_every_string_of_them_that_spells_a_numeral():
    strings = (''.join(letters) for length in range(1, _LONGEST_STRING_OF_PLAIN_LETTERS_TRIED + 1)
               for letters in itertools.product('IVXLCDM', repeat=length))
    assert ({string for string in strings if spells_a_numeral(string)}
            == {spelling for spelling in spellings_in_plain_letters()
                if len(spelling) <= _LONGEST_STRING_OF_PLAIN_LETTERS_TRIED})


def test_the_count_of_spellings_in_plain_letters():
    assert len(spellings_in_plain_letters()) == 24_695
