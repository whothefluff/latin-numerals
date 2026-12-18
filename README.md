# latin-numerals

Recognizes Roman numerals in Latin text,
for `whothefluff/python-latin-sources-processor` and `whothefluff/latin-macronizer`.
It runs on Python 3.11 and later, with the standard library alone.

```python
from latin_numerals import Recognition, Token, recognize

recognize([Token('progressus'), Token('milia'), Token('passuum'), Token('vi')])[-1] is Recognition.NUMERAL_OR_WORD
```

## Recognitions

Each token of a text gets one of four recognitions:

| Recognition | The token |
|---|---|
| `NUMERAL` | Spells a numeral that no Latin word spells, or the text marks it as a numeral and it spells one |
| `NOT_A_NUMERAL` | Is empty, has a character outside the numerals' letters and signs besides a final S, or is a Latin word that spells no numeral |
| `NUMERAL_OR_WORD` | Spells a Latin word and a numeral, or in capitals a Latin word and a numeral with its semis; or is a letter alone, or an unmarked S right after a numeral, recognized or not |
| `UNRECOGNIZED_NUMERAL` | Has the text's marks of a numeral and spells none, or has the numerals' letters alone or with a final S and spells neither a numeral nor a Latin word |

A `Token` carries the text's marks of a numeral:
`overline_bit_mask` and `box_bit_mask` (bit N for the Nth character, the dataset's `overlineBitMask` and `boxBitMask`),
`is_tagged_as_a_numeral` (TEI's `<num>`) and `is_alone_in_a_heading`.
A token marked as a numeral spells a numeral or is unrecognized, and a numeral alone in a heading is a numeral.
A U+0305 after a character overlines it too.
Inside a tagged numeral, a space between printed groups is no character of the numeral (`ciↄ ciↄ ciↄ`).

## Supported conventions

- The letters I, V, X, L, C, D and M in either case, and Unicode's Roman numeral characters.
- Additive and subtractive spellings: IIII and IV, VIIII and IX, CCCC and CD.
- Five ones for a five (IIIII, CCCCC), and a symbol at most five times in a row.
- Two taken from the next ten: IIX for 8, XXC for 80, CCM for 800.
- A count of ones before a thousand sign: IIICIↃ for 3,000.
- The apostrophus: IↃ for 500, CIↃ for 1,000, IↃↃ for 5,000,
  CCIↃↃ for 10,000, IↃↃↃ for 50,000 and CCCIↃↃↃ for 100,000,
  with Unicode's ↀ, ↁ, ↂ, ↇ and ↈ, its ↅ for 6 and ↆ for 50, and ∞ for 1,000.
- The hundred thousand up to five times in a row, with no sign for five hundred thousand:
  `ccciↄↄↄ ciↄ` for 101,000, and 599,999 at most in a numeral's own characters.
- An overline multiplies by 1,000,
  and the thousands can come overlined before the rest (`<hi rend="overline">xxxviii</hi>dccc` for 38,800)
  and after the hundred thousands (`ccciↄↄↄ ⅹ̅ⅹ̅ⅹ̅` for 130,000);
  a box multiplies by 100,000.

A spelling outside them is no numeral,
so a token of the numerals' characters alone that no Latin word spells is unrecognized (`vll`, `IIIDC`, `ivx`).
A numeral with a letter other than its semis after it in one token is no numeral (`IIIIstadium`).

## Latin words

`latin_numerals/latin_words.py` holds the Latin words of numeral letters, with or without an s after them:
those that spell a numeral too, each with its lemmas (`vi`, `ci`, `lix`),
and those that spell none (`id`, `vix`, `civis`, `iis`).
`tools/latin_words_of_numeral_letters.py` writes it
from Morpheus's analyses (a checkout of `whothefluff/morpheus-alatius-xml` built with `make`),
from the macronizer's `macrons.txt` (a form first on each line, and its lemma third)
and from the keys of Lewis & Short's entries (the producer's `lat.ls.perseus-eng2.xml`),
each word with i for j and v for u, the way editions in capitals print them:

```sh
python3 -I tools/latin_words_of_numeral_letters.py <morpheus-alatius-xml> <macrons.txt> <lat.ls.perseus-eng2.xml> latin_numerals/latin_words.py
```

Morpheus gets every spelling of a numeral in plain letters and every string of up to seven numeral letters,
each with and without an s after it, in lowercase and capitalized, with each v as v and as u (about ten minutes).
The macronizer's lexicon and Lewis & Short's entries add the words that its analyses miss (`lix`, `illim`)
and the longer ones (`dimidivm`).

## A numeral and its semis

An S right after a numeral can be its semis, a half (`II S` and `IIS` for 2½).
Apart and unmarked, the S is a numeral or a word, after an unrecognized numeral too (`VCCC S`).
In one token with the numeral, no supported convention spells it,
so the token is unrecognized (`CXIXS`, and `<num>IIS</num>` under the text's mark).
When a Latin word spells it too, the token is a numeral or a word in capitals (`IIS`, the dose and the pronoun alike),
and the word in small letters or with a capital first (`iis`, `Is`).

Why the word in small letters: canonical-latinLit at `ec4cd4e` has 13,439 tokens of ten such words
(`is`, `iis`, `vis`, `dis`, `diis`, `cis`, `lis`, `viis`, `ivs` and `mis`), 14 of them in capitals,
and the 10 halves found among them are all in capitals, in one edition of Celsus and one of Vitruvius.
A numeral or a word in every case would take 13,439 classifications by hand, against 14.
The limit: a half in small letters that a word spells passes for that word, with no failure,
until its edition tags it.

## Installation

```sh
pip install "latin-numerals @ git+https://github.com/whothefluff/latin-numerals@<commit>"
```

## Tests

```sh
python -m pip install -r requirements-dev.txt
python -m pytest
```

`tests/corpus_bare_spellings.tsv` and `tests/corpus_marked_numerals.tsv` hold every spelling of the numerals' characters
in canonical-latinLit's Latin editions at `ec4cd4e`, outside notes, with its recognition,
in small letters but where its capitals change that recognition (`IIS`).
