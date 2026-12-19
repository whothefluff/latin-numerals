"""Tells whether a string spells a Roman numeral from 1 to 599,999 by a convention of Latin texts, with its value."""
import itertools
import re
import unicodedata
from typing import Iterable, List, Mapping, NamedTuple

_UNICODE_S_ROMAN_NUMERAL_LETTERS = range(0x2160, 0x2180)
_PLAIN_LETTERS = frozenset('IVXLCDM')


class _Order(NamedTuple):
    """A power of ten, with the count of its ones that each of its digits is worth."""
    value_of_a_one: int
    ones_by_digit: Mapping[str, int]


# Texts write five with five ones too (IIIII, CCCCC)
_MOST_ONES_OF_A_DIGIT = 5
_MOST_ONES_AFTER_A_FIVE = 4


def _order(value_of_a_one: int, ones: Iterable[str], fives: Iterable[str],
           ones_by_digit_written_whole: Mapping[str, int]) -> _Order:
    """Returns a power of ten whose digits are ones in a row, a five with ones after it, or written whole."""
    ones_in_a_row = {one * count: count for one in ones for count in range(1, _MOST_ONES_OF_A_DIGIT + 1)}
    fives_with_ones = {five + one * count: 5 + count for five in fives for one in ones
                       for count in range(_MOST_ONES_AFTER_A_FIVE + 1)}
    return _Order(value_of_a_one, {**ones_by_digit_written_whole, **fives_with_ones, **ones_in_a_row})


_THOUSAND_SIGNS = ('M', 'CIↃ', 'ↀ', '∞')
_COUNT_BY_THOUSANDS_COUNTED_WITH_ONES_BEFORE_A_THOUSAND_SIGN = {
    'I' * count + thousand: count for count in range(2, 5) for thousand in _THOUSAND_SIGNS}
_UNITS = _order(1, ones=('I',), fives=('V',), ones_by_digit_written_whole={'IV': 4, 'IX': 9, 'IIX': 8, 'ↅ': 6})
_TENS = _order(10, ones=('X',), fives=('L', 'ↆ'), ones_by_digit_written_whole={'XL': 4, 'XC': 9, 'XXC': 8})
_HUNDREDS = _order(100, ones=('C',), fives=('D', 'IↃ'),
                   ones_by_digit_written_whole={'CD': 4, 'CM': 9, 'CCM': 8})
_THOUSANDS = _order(1_000, ones=_THOUSAND_SIGNS, fives=('IↃↃ', 'ↁ'),
                    ones_by_digit_written_whole=_COUNT_BY_THOUSANDS_COUNTED_WITH_ONES_BEFORE_A_THOUSAND_SIGN)
_TENS_OF_THOUSANDS = _order(10_000, ones=('CCIↃↃ', 'ↂ'), fives=('IↃↃↃ', 'ↇ'),
                            ones_by_digit_written_whole={})
_HUNDREDS_OF_THOUSANDS = _order(100_000, ones=('CCCIↃↃↃ', 'ↈ'), fives=(), ones_by_digit_written_whole={})
_ORDERS_FROM_THE_HIGHEST = (_HUNDREDS_OF_THOUSANDS, _TENS_OF_THOUSANDS, _THOUSANDS, _HUNDREDS, _TENS, _UNITS)


def _digit(order: _Order) -> str:
    longest_first = sorted(order.ones_by_digit, key=len, reverse=True)
    return '(?:' + '|'.join(map(re.escape, longest_first)) + ')'


def _digits_of(*orders: _Order) -> str:
    return '(?=.)' + ''.join(f'({_digit(order)})?' for order in orders)


_NUMERAL = re.compile(_digits_of(*_ORDERS_FROM_THE_HIGHEST))
_HUNDREDS_OF_THOUSANDS_ALONE = re.compile(_digit(_HUNDREDS_OF_THOUSANDS))
_NUMERAL_BELOW_A_THOUSAND = re.compile(_digits_of(_HUNDREDS, _TENS, _UNITS))
_NUMERAL_BELOW_A_HUNDRED = re.compile(_digits_of(_TENS, _UNITS))


def normalized(spelling: str) -> str:
    """Returns a spelling in capitals, with Unicode's Roman numeral letters (ⅹ, Ⅻ) as their plain letters."""
    return ''.join(unicodedata.normalize('NFKC', character) if ord(character) in _UNICODE_S_ROMAN_NUMERAL_LETTERS
                   else character for character in spelling).upper()


def spells_a_numeral(normalized_spelling: str) -> bool:
    """Returns whether a normalized spelling is a Roman numeral from 1 to 599,999."""
    return _NUMERAL.fullmatch(normalized_spelling) is not None


def spells_hundreds_of_thousands(normalized_spelling: str) -> bool:
    """Returns whether a normalized spelling is one to five signs of the hundred thousand and nothing else."""
    return _HUNDREDS_OF_THOUSANDS_ALONE.fullmatch(normalized_spelling) is not None


def spells_a_numeral_below_a_thousand(normalized_spelling: str) -> bool:
    """Returns whether a normalized spelling is a Roman numeral from 1 to 999."""
    return _NUMERAL_BELOW_A_THOUSAND.fullmatch(normalized_spelling) is not None


def spells_a_numeral_below_a_hundred(normalized_spelling: str) -> bool:
    """Returns whether a normalized spelling is a Roman numeral from 1 to 99."""
    return _NUMERAL_BELOW_A_HUNDRED.fullmatch(normalized_spelling) is not None


def value_of_a_numeral(normalized_spelling: str) -> int:
    """Returns the value of a normalized spelling of a Roman numeral from 1 to 599,999."""
    numeral = _NUMERAL.fullmatch(normalized_spelling)
    if numeral is None:
        raise ValueError(f"'{normalized_spelling}' spells no Roman numeral.")
    return sum(order.value_of_a_one * order.ones_by_digit[digit]
               for order, digit in zip(_ORDERS_FROM_THE_HIGHEST, numeral.groups()) if digit is not None)


def _digits_in_plain_letters(order: _Order) -> List[str]:
    """Returns an order's digits in the letters I, V, X, L, C, D and M, after an empty digit for no digit."""
    return [''] + sorted(digit for digit in order.ones_by_digit if set(digit) <= _PLAIN_LETTERS)


def spellings_in_plain_letters() -> List[str]:
    """Returns every spelling of a numeral in the letters I, V, X, L, C, D and M, in capitals and sorted."""
    # The hundred thousand has no plain letters (CCCIↃↃↃ, ↈ), and so no spelling here
    orders = (_TENS_OF_THOUSANDS, _THOUSANDS, _HUNDREDS, _TENS, _UNITS)
    return sorted({''.join(digits) for digits in itertools.product(*map(_digits_in_plain_letters, orders))} - {''})
