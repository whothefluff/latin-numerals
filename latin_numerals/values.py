"""Reads a Roman numeral's characters with the overline or the box over them: whether they spell one, and its value."""
from typing import Sequence, Tuple

from latin_numerals.spellings import (spells_a_numeral, spells_a_numeral_below_a_hundred,
                                      spells_a_numeral_below_a_thousand, spells_hundreds_of_thousands,
                                      value_of_a_numeral)
from latin_numerals.tokens import Character, Token, characters_of, letters_of

_TIMES_UNDER_AN_OVERLINE = 1_000
_TIMES_IN_A_BOX = 100_000


def value_of(token: Token) -> int:
    """Returns the one integer that a token's characters spell with the overline or the box over them."""
    characters = characters_of(token)
    if not spells_a_numeral_with_the_marks(characters):
        raise ValueError(f"'{token.spelling}' spells no numeral with its marks, so it has no value.")
    return _value_with_the_marks(characters)


def spells_a_numeral_with_the_marks(characters: Sequence[Character]) -> bool:
    is_in_a_box = [character.is_in_a_box for character in characters]
    # A box's top can be typed as an overline, which multiplies nothing then
    return (spells_a_numeral(letters_of(characters)) if all(is_in_a_box)
            else not any(is_in_a_box) and _spells_a_numeral_with_the_overlines(characters))


def _spells_a_numeral_with_the_overlines(characters: Sequence[Character]) -> bool:
    is_overlined = [character.is_overlined for character in characters]
    return (_spells_a_numeral_overlined_in_part(characters) if any(is_overlined) and not all(is_overlined)
            else spells_a_numeral(letters_of(characters)))


def _spells_a_numeral_overlined_in_part(characters: Sequence[Character]) -> bool:
    """Returns whether overlined thousands stand after hundred thousands, before a rest, or between both."""
    before_the_overline, from_the_first_overlined_to_the_last, after_the_overline = _split_at_the_overline(characters)
    hundreds_of_thousands = letters_of(before_the_overline)
    thousands = letters_of(from_the_first_overlined_to_the_last)
    rest = letters_of(after_the_overline)
    return (all(character.is_overlined for character in from_the_first_overlined_to_the_last)
            and (spells_hundreds_of_thousands(hundreds_of_thousands) and spells_a_numeral_below_a_hundred(thousands)
                 if hundreds_of_thousands else spells_a_numeral(thousands))
            and (not rest or spells_a_numeral_below_a_thousand(rest)))


def _split_at_the_overline(characters: Sequence[Character]) -> Tuple[Sequence[Character], Sequence[Character],
                                                                     Sequence[Character]]:
    """Returns the characters before the first overlined one, from it to the last overlined one, and after that."""
    is_overlined = [character.is_overlined for character in characters]
    first_overlined = is_overlined.index(True)
    after_the_last_overlined = len(is_overlined) - is_overlined[::-1].index(True)
    return (characters[:first_overlined], characters[first_overlined:after_the_last_overlined],
            characters[after_the_last_overlined:])


def _value_with_the_marks(characters: Sequence[Character]) -> int:
    if all(character.is_in_a_box for character in characters):
        value = _TIMES_IN_A_BOX * value_of_a_numeral(letters_of(characters))
    elif any(character.is_overlined for character in characters):
        value = _value_with_an_overline(characters)
    else:
        value = value_of_a_numeral(letters_of(characters))
    return value


def _value_with_an_overline(characters: Sequence[Character]) -> int:
    before_the_overline, under_the_overline, after_the_overline = _split_at_the_overline(characters)
    return sum(times * value_of_a_numeral(letters_of(part))
               for part, times in ((before_the_overline, 1), (under_the_overline, _TIMES_UNDER_AN_OVERLINE),
                                   (after_the_overline, 1)) if part)
