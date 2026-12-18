"""Recognizes the Roman numerals among a Latin text's tokens, by their spelling and by the marks of the text."""
from dataclasses import dataclass
from enum import Enum
from typing import FrozenSet, List, NamedTuple, Sequence

from latin_numerals.latin_words import (LATIN_WORDS_OF_NUMERAL_LETTERS_THAT_SPELL_NO_NUMERAL,
                                        LEMMAS_OF_LATIN_WORDS_SPELLED_LIKE_NUMERALS)
from latin_numerals.spellings import (normalized, spells_a_numeral, spells_a_numeral_below_a_hundred,
                                      spells_a_numeral_below_a_thousand, spells_hundreds_of_thousands)

_NUMERAL_LETTERS: FrozenSet[str] = frozenset('IVXLCDMivxlcdm')
_ROMAN_NUMERAL_CHARACTERS_OF_UNICODE = range(0x2160, 0x2189)
_INFINITY_SIGN = '∞'
# Open O, typed for the reversed C of the apostrophus (IƆXX): no Latin word has it
_STAND_INS_FOR_THE_REVERSED_C: FrozenSet[str] = frozenset('Ɔɔ')
_COMBINING_OVERLINE = '\u0305'
_SPACE_BETWEEN_PRINTED_GROUPS = ' '
_SEMIS = 'S'


class Recognition(Enum):
    """A token's kind among Roman numerals and words."""
    NUMERAL = 'numeral'
    NOT_A_NUMERAL = 'not a numeral'
    NUMERAL_OR_WORD = 'numeral or word'
    UNRECOGNIZED_NUMERAL = 'unrecognized numeral'


@dataclass(frozen=True)
class Token:
    """A token of a Latin text, with its marks of a numeral: overline and box bit masks, a tag, a heading."""
    spelling: str
    overline_bit_mask: int = 0
    box_bit_mask: int = 0
    is_tagged_as_a_numeral: bool = False
    is_alone_in_a_heading: bool = False


class _Character(NamedTuple):
    character: str
    is_overlined: bool
    is_in_a_box: bool


def recognize(tokens: Sequence[Token]) -> List[Recognition]:
    """Returns the recognition of each token of a text, whose tokens come in order and without white space."""
    recognitions: List[Recognition] = []
    for token in tokens:
        follows_what_may_be_a_numeral = bool(recognitions) and recognitions[-1] is not Recognition.NOT_A_NUMERAL
        recognitions.append(_recognition_of(token, follows_what_may_be_a_numeral))
    return recognitions


def _recognition_of(token: Token, follows_what_may_be_a_numeral: bool) -> Recognition:
    characters = _characters_of(token)
    is_marked_as_a_numeral = token.is_tagged_as_a_numeral or any(
        character.is_overlined or character.is_in_a_box for character in characters)
    has_numeral_signs = any(_is_a_numeral_sign(character.character) for character in characters)
    is_of_numeral_letters_with_or_without_a_semis = (_is_of_numeral_letters(characters)
                                                     or _is_of_numeral_letters_and_a_semis(characters))
    may_be_a_word = is_of_numeral_letters_with_or_without_a_semis and not is_marked_as_a_numeral
    is_a_latin_word_that_spells_no_numeral = (
        may_be_a_word and token.spelling.lower() in LATIN_WORDS_OF_NUMERAL_LETTERS_THAT_SPELL_NO_NUMERAL)
    is_an_unmarked_s = token.spelling.upper() == _SEMIS and not is_marked_as_a_numeral
    if follows_what_may_be_a_numeral and is_an_unmarked_s:
        recognition = Recognition.NUMERAL_OR_WORD
    elif not (is_marked_as_a_numeral or has_numeral_signs or is_of_numeral_letters_with_or_without_a_semis):
        recognition = Recognition.NOT_A_NUMERAL
    elif _spells_a_numeral_with_the_marks(characters):
        recognition = _recognition_of_a_numeral(token, is_marked_as_a_numeral or has_numeral_signs)
    elif is_a_latin_word_that_spells_no_numeral and _spells_in_capitals_a_numeral_and_its_semis(token.spelling):
        recognition = Recognition.NUMERAL_OR_WORD
    elif is_a_latin_word_that_spells_no_numeral:
        recognition = Recognition.NOT_A_NUMERAL
    else:
        recognition = Recognition.UNRECOGNIZED_NUMERAL
    return recognition


def _recognition_of_a_numeral(token: Token, is_marked_as_a_numeral_or_with_signs: bool) -> Recognition:
    if is_marked_as_a_numeral_or_with_signs or token.is_alone_in_a_heading:
        recognition = Recognition.NUMERAL
    elif _may_be_a_letter_or_a_word(token.spelling.lower()):
        recognition = Recognition.NUMERAL_OR_WORD
    else:
        recognition = Recognition.NUMERAL
    return recognition


def _characters_of(token: Token) -> List[_Character]:
    """Returns a token's characters without spaces, each overlined by the mask or by a U+0305 after it."""
    characters: List[_Character] = []
    for place, character in enumerate(token.spelling):
        if character == _COMBINING_OVERLINE and characters:
            characters[-1] = characters[-1]._replace(is_overlined=True)
        elif character != _SPACE_BETWEEN_PRINTED_GROUPS:
            characters.append(_Character(character, bool(token.overline_bit_mask >> place & 1),
                                         bool(token.box_bit_mask >> place & 1)))
    return characters


def _is_of_numeral_letters(characters: Sequence[_Character]) -> bool:
    return bool(characters) and all(character.character in _NUMERAL_LETTERS for character in characters)


def _is_of_numeral_letters_and_a_semis(characters: Sequence[_Character]) -> bool:
    return (len(characters) > 1 and characters[-1].character.upper() == _SEMIS
            and _is_of_numeral_letters(characters[:-1]))


def _spells_in_capitals_a_numeral_and_its_semis(spelling: str) -> bool:
    # Small letters leave a word alone: canonical-latinLit has 13,425 such tokens, and no half known among them
    return spelling.isupper() and spelling.endswith(_SEMIS) and spells_a_numeral(normalized(spelling[:-1]))


def _is_a_numeral_sign(character: str) -> bool:
    return (ord(character) in _ROMAN_NUMERAL_CHARACTERS_OF_UNICODE or character == _INFINITY_SIGN
            or character in _STAND_INS_FOR_THE_REVERSED_C)


def _letters_of(characters: Sequence[_Character]) -> str:
    return normalized(''.join(character.character for character in characters))


def _spells_a_numeral_with_the_marks(characters: Sequence[_Character]) -> bool:
    is_in_a_box = [character.is_in_a_box for character in characters]
    # A box's top can be typed as an overline, which multiplies nothing then
    return (spells_a_numeral(_letters_of(characters)) if all(is_in_a_box)
            else not any(is_in_a_box) and _spells_a_numeral_with_the_overlines(characters))


def _spells_a_numeral_with_the_overlines(characters: Sequence[_Character]) -> bool:
    is_overlined = [character.is_overlined for character in characters]
    return (_spells_a_numeral_overlined_in_part(characters) if any(is_overlined) and not all(is_overlined)
            else spells_a_numeral(_letters_of(characters)))


def _spells_a_numeral_overlined_in_part(characters: Sequence[_Character]) -> bool:
    """Returns whether overlined thousands stand after hundred thousands, before a rest, or between both."""
    is_overlined = [character.is_overlined for character in characters]
    first_overlined = is_overlined.index(True)
    after_the_last_overlined = len(is_overlined) - is_overlined[::-1].index(True)
    hundreds_of_thousands = _letters_of(characters[:first_overlined])
    thousands = _letters_of(characters[first_overlined:after_the_last_overlined])
    rest = _letters_of(characters[after_the_last_overlined:])
    return (all(is_overlined[first_overlined:after_the_last_overlined])
            and (spells_hundreds_of_thousands(hundreds_of_thousands) and spells_a_numeral_below_a_hundred(thousands)
                 if hundreds_of_thousands else spells_a_numeral(thousands))
            and (not rest or spells_a_numeral_below_a_thousand(rest)))


def _may_be_a_letter_or_a_word(lowercase_spelling: str) -> bool:
    # A letter alone can stand for itself: a figure's point, a manuscript's siglum
    is_a_letter_alone = len(lowercase_spelling) == 1
    return is_a_letter_alone or lowercase_spelling in LEMMAS_OF_LATIN_WORDS_SPELLED_LIKE_NUMERALS
