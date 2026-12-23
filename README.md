# latin-numerals

Recognizes Roman numerals in Latin text, and gives a numeral's value and a number's Latin words,
for `whothefluff/python-latin-sources-processor` and `whothefluff/latin-macronizer`.
It runs on Python 3.11 and later, with the standard library alone.

```python
from latin_numerals import Kind, Recognition, Token, forms_of, is_a_form_of, recognize, value_of

recognize([Token('progressus'), Token('milia'), Token('passuum'), Token('vi')])[-1] is Recognition.NUMERAL_OR_WORD
value_of(Token('XIII', box_bit_mask=0b1111)) == 1_300_000
'tertiam decimam' in forms_of(13, Kind.ORDINAL)
is_a_form_of('terdeciēns centēna mīlia', 1_300_000)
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

Why no irregular subtraction (IC, ID, VX) and no VIX for 16:
`dic`, `id` and `vix` would spell numerals too,
common words with 568, 16,945 and 2,072 tokens in canonical-latinLit at `ec4cd4e`.
Why no thousands before the rest without an overline (IIIDC):
the text alone leaves such a spelling open.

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

## Values

`value_of(token)` gives the value of a token that spells a numeral with its marks, one integer:
the sum of its digits, one for each power of ten,
a thousand times that sum under an overline, and a hundred thousand times in a box.
Overlined thousands before a rest or after hundred thousands count with the digits around them:
`<hi rend="overline">xxxviii</hi>dccc` is 38,800, and `ccciↄↄↄ ⅹ̅ⅹ̅ⅹ̅` 130,000.
A spelling that a Latin word has too gets its numeral's value (`vi` is 6),
since which of the two it is stays the text's.
A token that spells no numeral with its marks has no value, and `value_of` raises a `ValueError` for it:
a Latin word, an unrecognized numeral, and the S of a semis, alone or after its numeral, since a half is no integer.

## Number words

`forms_of(value, kind)` gives every form of a number's Latin words of one kind,
`Kind.CARDINAL`, `Kind.ORDINAL`, `Kind.DISTRIBUTIVE` or `Kind.ADVERB`:
each variant, in each case, gender and number of that kind.
A form is a word or a run of words in small letters, with composed macrons and one space between two words:
`tertiam decimam`, `ūnum et vīgintī mīlia`, `terdeciēns centēna mīlia`.
`is_a_form_of(words, value)` tells whether a word or a run of words is one of those forms, of any kind.
It composes each macron with its vowel before the comparison, and changes nothing else:
a word without its macrons, with a capital or with a second space is no form.
The package picks no form for an occurrence: its kind, case, gender and number are the text's.

Every form comes from a rule, and the package's tables hold the words outside every rule alone:
the words of 1 to 10, the first parts of the teens, the stems of the tens and of the hundreds, and `mīlle`.
The forms are those of five cases and three genders:
a cardinal's plural, with both numbers for `ūnus` alone, an ordinal's two numbers, and a distributive's plural.

### Reach

The cardinals, the ordinals and the distributives have words for every number from 1 to 999,999.
The adverbs have them from 1 to 999, and for each count of thousands with no rest, from 1,000 to 999,000.
From a million on a number has words when it is a count of hundred thousands,
and that count is within the adverbs' own reach: 1,300,000, and 2,700,000,000 for 27,000 hundred thousands.
An adverb has them for such a count of thousands too: `mīliēs mīliēs` for a thousand thousand times.
For any other number `forms_of` raises a `ValueError`, with no word in its place,
and so does `is_a_form_of` for a number outside the reach of all four kinds.
Why: no grammar gives a rule for those words.

### Rules

The forms and their macrons are those of three grammars:
Allen and Greenough's *New Latin Grammar* of 1903 (A&G), §§133 to 138,
Bennett's *New Latin Grammar* (B), §§79 to 81,
and Gildersleeve and Lodge's *Latin Grammar*, third edition (G&L), §§94 to 98.
The x of 600 in its cardinal and its ordinal is from Lewis and Short's *Latin Dictionary* (L&S),
which calls it the less correct spelling.

| The words | Their rule | Grammar |
|---|---|---|
| 1 to 10 | Each kind's own words: `ūnus`, `prīmus`, `singulī`, `semel`. The second is `secundus` or `alter`, and three each `ternī` or `trīnī` | A&G §§133, 136, 138 |
| The adverbs of 5 to 10 | The cardinal's stem with `-iēns` or `-iēs`: `quīnquiēns`, `quīnquiēs` | A&G §138; G&L §98 R.1 |
| The cardinals of 11 to 19 | A first part and `-decim` (`ūndecim` to `novendecim`), `sexdecim` too, or `decem` and the unit, with a conjunction or without one | A&G §133; B §79; G&L §96.1 |
| 11 and 12 in the other kinds | The same first part before the ten: `ūndecimus`, `duodēnī`, `duodeciēns` | A&G §§133, 136, 138 |
| 13 to 19 in the other kinds | The unit and the ten in two words: `tertius decimus`, `ternī dēnī`, `ter deciēs`. An ordinal's ten and an adverb's can stand first, with a conjunction or without one: `deciēs quīnquiēs` | A&G §§133, 136; B §79; G&L §98 |
| The adverbs of 11 to 19 besides | The teens' first part up to 16 (`tredeciēs`, `sēdeciēns`), and `terdeciēns`, `quaterdeciēns` and `septiēsdeciēns` in one word | A&G §138; G&L §98 |
| The tens | A stem for each: `vīgintī` and `trīgintā`, then `-intā`; `-ēnsimus` or `-ēsimus`; `-ēnī`; `-iēns` or `-iēs`. The twentieth is `vīgēnsimus` too | A&G §133 with note 1, §§136, 138 |
| 21 to 99 | The ten and then the unit, with a conjunction or without one, or the unit first with a conjunction. A cardinal, an ordinal and a distributive take the unit first without one too. An ordinal's unit before its ten is `ūnus` for the first | A&G §133, §135 a; B §79, §81.1; G&L §96.3 |
| A conjunction | `et` or `atque` before any word, and `ac` before a consonant: `ūnus atque vīgintī`, `vīciēs ac septiēs` | G&L §96.3; A&G §138 a |
| A number that ends in 8 or 9, from 18 to 99 | `duodē-` or `ūndē-` before the next ten too, in each kind: `duodētrīgintā`, `ūndēvīcēnsimus`. `ūndēcentum` for 99, and no `duodēcentum` | A&G §133 note 2; B §81.2; G&L §96.2 |
| The hundreds | A stem for each: `centum`, and `ducentī` declined; `-ēnsimus` or `-ēsimus`; `-ēnī` without the stem's `-ent-` from 200 on; `-iēns` or `-iēs`. Six hundred has a stem in x too: `sexcentī`, `sexcentēsimus`, `sexcēnī`, `sexcentiēs` | A&G §§133, 136, 138; G&L §§97, 98; L&S, `sescenti` and the three entries after it |
| 1,000 | `mīlle`; `mīllēnsimus`; `mīllēnī` or `singula mīlia`; `mīliēns` or `mīlliēns` | A&G §§133, 136, 138; B §79; G&L §98 |
| The thousands from 2,000 on | Their count before them: a neuter cardinal before `mīlia` or `mīllia`, a neuter distributive there for a distributive and for a cardinal, an adverb before `mīllēnsimus` or `mīliēns`. Poetry has a cardinal's adverb before `mīlle` too: `bis mīlle` | A&G §§133, 134 d, 135 c, 136; B §79; G&L §94 |
| The parts of one number | From the highest part down, with a conjunction after the highest part or with none. The lower of two words can stand first, with a conjunction. After a higher part, the ten stands before its unit without one | A&G §135 b; B §81.3; G&L §96.4, §97 R.4 |
| An adverb multiplied | A unit's adverb from `bis` on right before a ten's from `vīciēns` on, for their product alone: `bis vīciēs` for forty times | G&L §98 |
| A count of hundred thousands from 1,000,000 on | The count's adverb before `centēna mīlia` in a cardinal and a distributive, before `centiēs mīllēsimus` in an ordinal, and before `centiēs mīliēs` in an adverb. A cardinal can leave `centēna mīlia` out, or have `centum mīlia`, and counts so from 200,000 on: `septiēs centēna mīlia` | A&G §135 d, §138 a; B §79; G&L §94, §96.6; Pliny's `septies` for 700,000 |
| A count of thousands from 1,000,000 times on | The count's adverb before `mīliēns`: `mīliēs mīliēs` | G&L §98 |
| The declined words | `ūnus` and `alter` with `-īus` and `-ī`; `duo` with `duum` and the accusative `duo`; `trēs` with `trīs`; the hundreds and the distributives like the plural of `bonus`, with a genitive in `-um` too, but `singulōrum` alone | A&G §134; G&L §95 with notes, §97 R.1 |

Outside the rules, and so no forms:

- The spellings that the grammars give for early, late or inscribed Latin:
  `oinos`, `dua`, `duom`, `quattor`, `meilia`, `quīnctus`, `septumus`, `decumus`, `-ēnsumus`, `trecentēnī`.
- An adverb's unit right before its ten with no conjunction, for their sum:
  an adverb right before a higher one multiplies it, so `bis vīciēs` is a form of 40 and none of 22.
  A&G's `semel vīciēns` for 21 reads for twenty times by G&L §98, and is a form of neither number.
  The teens are no such case: `ter deciēs` is thirteen times.
- A conjunction other than `et`, `atque` and `ac`, the enclitic `-que` among them.
- The vocative, which differs from the nominative in a masculine singular in `-us` alone.
- The multiplicatives, the proportionals and the fractions, the semis among them.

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
`tests/corpus_values_of_tagged_numerals.tsv` holds every `<num>` of those editions
whose `n` or `value` states the value of its letters, 169 of the 179 with one.
The other 10 state another value than their letters, or have letters of no numeral.
