"""Tells whether a string spells a Roman numeral from 1 to 599,999 by a convention of Latin texts."""
import itertools
import re
import unicodedata
from typing import Iterable, List, NamedTuple, Tuple

_UNICODE_S_ROMAN_NUMERAL_LETTERS = range(0x2160, 0x2180)
_PLAIN_LETTERS = frozenset('IVXLCDM')


class _Order(NamedTuple):
    """A power of ten's symbols: its one, its five, and its digits written whole."""
    ones: Tuple[str, ...]
    fives: Tuple[str, ...]
    whole_digits: Tuple[str, ...] = ()


_THOUSAND_SIGNS = ('M', 'CIↃ', 'ↀ', '∞')
_THOUSANDS_COUNTED_BY_ONES_BEFORE_A_THOUSAND_SIGN = tuple('I' * count + thousand
                                                          for count in range(2, 5) for thousand in _THOUSAND_SIGNS)
_UNITS = _Order(ones=('I',), fives=('V',), whole_digits=('IV', 'IX', 'IIX', 'ↅ'))
_TENS = _Order(ones=('X',), fives=('L', 'ↆ'), whole_digits=('XL', 'XC', 'XXC'))
_HUNDREDS = _Order(ones=('C',), fives=('D', 'IↃ'), whole_digits=('CD', 'CM', 'CCM'))
_THOUSANDS = _Order(ones=_THOUSAND_SIGNS, fives=('IↃↃ', 'ↁ'),
                    whole_digits=_THOUSANDS_COUNTED_BY_ONES_BEFORE_A_THOUSAND_SIGN)
_TENS_OF_THOUSANDS = _Order(ones=('CCIↃↃ', 'ↂ'), fives=('IↃↃↃ', 'ↇ'))
_HUNDREDS_OF_THOUSANDS = _Order(ones=('CCCIↃↃↃ', 'ↈ'), fives=())
# Texts write five with five ones too (IIIII, CCCCC)
_MOST_ONES_OF_A_DIGIT = 5
_MOST_ONES_AFTER_A_FIVE = 4


def _any_of(alternatives: Iterable[str]) -> str:
    return '(?:' + '|'.join(alternatives) + ')'


def _digit(order: _Order) -> str:
    ones = [f'(?:{re.escape(one)}){{1,{_MOST_ONES_OF_A_DIGIT}}}' for one in order.ones]
    fives_with_ones = [f'{re.escape(five)}(?:{re.escape(one)}){{0,{_MOST_ONES_AFTER_A_FIVE}}}'
                       for five in order.fives for one in order.ones]
    return _any_of([re.escape(digit) for digit in order.whole_digits] + fives_with_ones + ones)


def _digits_of(*orders: _Order) -> str:
    return '(?=.)' + ''.join(f'{_digit(order)}?' for order in orders)


_NUMERAL = re.compile(_digits_of(_HUNDREDS_OF_THOUSANDS, _TENS_OF_THOUSANDS, _THOUSANDS, _HUNDREDS, _TENS, _UNITS))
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


def _digits_in_plain_letters(order: _Order) -> List[str]:
    """Returns an order's digits in the letters I, V, X, L, C, D and M, after an empty digit for no digit."""
    ones = [one * count for one in order.ones for count in range(1, _MOST_ONES_OF_A_DIGIT + 1)]
    fives_with_ones = [five + one * count for five in order.fives for one in order.ones
                       for count in range(_MOST_ONES_AFTER_A_FIVE + 1)]
    return [''] + sorted({digit for digit in [*order.whole_digits, *fives_with_ones, *ones]
                          if set(digit) <= _PLAIN_LETTERS})


def spellings_in_plain_letters() -> List[str]:
    """Returns every spelling of a numeral in the letters I, V, X, L, C, D and M, in capitals and sorted."""
    # The hundred thousand has no plain letters (CCCIↃↃↃ, ↈ), and so no spelling here
    orders = (_TENS_OF_THOUSANDS, _THOUSANDS, _HUNDREDS, _TENS, _UNITS)
    return sorted({''.join(digits) for digits in itertools.product(*map(_digits_in_plain_letters, orders))} - {''})
