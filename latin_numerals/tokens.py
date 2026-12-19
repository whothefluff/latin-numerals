"""Reads a token of a Latin text character by character, each with the text's marks of a numeral over it."""
from dataclasses import dataclass
from typing import List, NamedTuple, Sequence

from latin_numerals.spellings import normalized

_COMBINING_OVERLINE = '\u0305'
_SPACE_BETWEEN_PRINTED_GROUPS = ' '


@dataclass(frozen=True)
class Token:
    """A token of a Latin text, with its marks of a numeral: overline and box bit masks, a tag, a heading."""
    spelling: str
    overline_bit_mask: int = 0
    box_bit_mask: int = 0
    is_tagged_as_a_numeral: bool = False
    is_alone_in_a_heading: bool = False


class Character(NamedTuple):
    character: str
    is_overlined: bool
    is_in_a_box: bool


def characters_of(token: Token) -> List[Character]:
    """Returns a token's characters without spaces, each overlined by the mask or by a U+0305 after it."""
    characters: List[Character] = []
    for place, character in enumerate(token.spelling):
        if character == _COMBINING_OVERLINE and characters:
            characters[-1] = characters[-1]._replace(is_overlined=True)
        elif character != _SPACE_BETWEEN_PRINTED_GROUPS:
            characters.append(Character(character, bool(token.overline_bit_mask >> place & 1),
                                        bool(token.box_bit_mask >> place & 1)))
    return characters


def letters_of(characters: Sequence[Character]) -> str:
    return normalized(''.join(character.character for character in characters))
