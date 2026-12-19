import itertools

import pytest

from latin_numerals.spellings import (normalized, spellings_in_plain_letters, spells_a_numeral,
                                      spells_a_numeral_below_a_hundred, spells_a_numeral_below_a_thousand,
                                      spells_hundreds_of_thousands, value_of_a_numeral)

_LONGEST_STRING_OF_PLAIN_LETTERS_TRIED = 6
_SIGNS_FROM_THE_HIGHEST = ((100_000, 'ↈ'), (50_000, 'ↇ'), (10_000, 'ↂ'), (5_000, 'ↁ'), (1_000, 'M'), (500, 'D'),
                           (100, 'C'), (50, 'L'), (10, 'X'), (5, 'V'), (1, 'I'))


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


@pytest.mark.parametrize('spelling, value', [
    ('I', 1), ('IIII', 4), ('IV', 4), ('IIIII', 5), ('VIIII', 9), ('IX', 9), ('IIX', 8), ('ↅ', 6), ('Ⅻ', 12),
    ('XXXX', 40), ('XL', 40), ('ↆ', 50), ('XXXXXVIIII', 59), ('XXC', 80), ('XC', 90), ('LXXXXVIIII', 99),
    ('CCCC', 400), ('CD', 400), ('CCCCC', 500), ('IↃ', 500), ('CCM', 800), ('CM', 900), ('DCCCC', 900),
    ('M', 1_000), ('CIↃ', 1_000), ('ↀ', 1_000), ('∞', 1_000), ('CIↃIↃ', 1_500), ('IIM', 2_000), ('IIICIↃ', 3_000),
    ('MMMCMXCIX', 3_999), ('IIII∞', 4_000), ('IↃↃ', 5_000), ('ↁ', 5_000), ('IↃↃCIↃCIↃ', 7_000),
    ('CCIↃↃ', 10_000), ('ↂ', 10_000), ('IↃↃↃ', 50_000), ('ↇ', 50_000), ('IↃↃↃCCIↃↃ', 60_000),
    ('CCCIↃↃↃ', 100_000), ('ↈ', 100_000), ('CCCIↃↃↃCIↃ', 101_000), ('ↈↈↈↈↈↇↂↂↂↂↁMMMMDCCCCLXXXXVIIII', 599_999),
])
def test_the_value_of_a_spelling(spelling, value):
    assert value_of_a_numeral(normalized(spelling)) == value


def _with_each_sign_as_often_as_its_value_fits(number: int) -> str:
    spelling = ''
    for value, sign in _SIGNS_FROM_THE_HIGHEST:
        spelling += sign * (number // value)
        number %= value
    return spelling


def test_every_number_from_1_to_599_999_is_the_value_of_a_spelling():
    assert [number for number in range(1, 600_000)
            if value_of_a_numeral(_with_each_sign_as_often_as_its_value_fits(number)) != number] == []


@pytest.mark.parametrize('spelling', ['', 'VIX', 'IIIDC', 'IIS', 'ↈↈↈↈↈↈ'])
def test_a_spelling_of_no_numeral_has_no_value(spelling):
    with pytest.raises(ValueError):
        value_of_a_numeral(normalized(spelling))
