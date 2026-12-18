"""Tests every spelling of numeral characters in canonical-latinLit's Latin editions at ec4cd4e, outside notes,
and every bare one of numeral letters with an s after them."""
import csv
import pathlib
from typing import Dict, List

import pytest

from latin_numerals import Recognition, Token, recognize

_TESTS = pathlib.Path(__file__).parent


def _rows_of(table: str) -> List[Dict[str, str]]:
    with open(_TESTS / table, encoding='utf-8', newline='') as rows:
        return list(csv.DictReader(rows, delimiter='\t', quoting=csv.QUOTE_NONE))


@pytest.mark.parametrize('row', _rows_of('corpus_bare_spellings.tsv'), ids=lambda row: row['spelling'])
def test_a_bare_spelling_of_numeral_letters_with_or_without_an_s(row):
    assert recognize([Token(row['spelling'])]) == [Recognition(row['recognition'])]


@pytest.mark.parametrize('row', _rows_of('corpus_marked_numerals.tsv'), ids=lambda row: row['first place'])
def test_a_numeral_marked_or_with_signs(row):
    token = Token(row['spelling'], overline_bit_mask=int(row['overline bit mask']),
                  box_bit_mask=int(row['box bit mask']), is_tagged_as_a_numeral=row['tagged as a numeral'] == 'yes')
    assert recognize([token]) == [Recognition(row['recognition'])]
