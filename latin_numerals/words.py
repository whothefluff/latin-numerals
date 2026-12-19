"""Gives every form of a number's Latin words, with macrons: its cardinal, ordinal, distributive and adverb."""
import abc
import itertools
import re
import unicodedata
from enum import Enum
from types import MappingProxyType
from typing import Dict, FrozenSet, Iterable, List, Mapping, NamedTuple, Set, Tuple

_CONJUNCTIONS_BEFORE_ANY_WORD = ('et', 'atque')
_CONJUNCTION_BEFORE_A_CONSONANT_ALONE = 'ac'
_VOWELS = frozenset('aeiouāēīōū')
_ONE_HUNDRED_THOUSAND = 100_000
_ONE_MILLION = 1_000_000


class Kind(Enum):
    """A kind of Latin number word."""
    CARDINAL = 'cardinal'
    ORDINAL = 'ordinal'
    DISTRIBUTIVE = 'distributive'
    ADVERB = 'adverb'


class _Number(Enum):
    SINGULAR = 'singular'
    PLURAL = 'plural'


class _Case(Enum):
    NOMINATIVE = 'nominative'
    GENITIVE = 'genitive'
    DATIVE = 'dative'
    ACCUSATIVE = 'accusative'
    ABLATIVE = 'ablative'


class _Gender(Enum):
    MASCULINE = 'masculine'
    FEMININE = 'feminine'
    NEUTER = 'neuter'


class _Inflection(NamedTuple):
    number: _Number
    case: _Case
    gender: _Gender


_EVERY_INFLECTION = [_Inflection(*inflection) for inflection in itertools.product(_Number, _Case, _Gender)]
_MASCULINE_FEMININE_AND_NEUTER_ENDINGS_BY_NUMBER_AND_CASE: Dict[Tuple[_Number, _Case], Tuple[str, str, str]] = {
    (_Number.SINGULAR, _Case.NOMINATIVE): ('us', 'a', 'um'),
    (_Number.SINGULAR, _Case.GENITIVE): ('ī', 'ae', 'ī'),
    (_Number.SINGULAR, _Case.DATIVE): ('ō', 'ae', 'ō'),
    (_Number.SINGULAR, _Case.ACCUSATIVE): ('um', 'am', 'um'),
    (_Number.SINGULAR, _Case.ABLATIVE): ('ō', 'ā', 'ō'),
    (_Number.PLURAL, _Case.NOMINATIVE): ('ī', 'ae', 'a'),
    (_Number.PLURAL, _Case.GENITIVE): ('ōrum', 'ārum', 'ōrum'),
    (_Number.PLURAL, _Case.DATIVE): ('īs', 'īs', 'īs'),
    (_Number.PLURAL, _Case.ACCUSATIVE): ('ōs', 'ās', 'a'),
    (_Number.PLURAL, _Case.ABLATIVE): ('īs', 'īs', 'īs'),
}
_ENDING_OF_THE_FIRST_AND_SECOND_DECLENSIONS_BY_INFLECTION: Dict[_Inflection, str] = {
    _Inflection(number, case, gender): ending
    for (number, case), endings in _MASCULINE_FEMININE_AND_NEUTER_ENDINGS_BY_NUMBER_AND_CASE.items()
    for gender, ending in zip(_Gender, endings)}
_SHORT_ENDING_OF_THE_GENITIVE_PLURAL = 'um'


class _Adjective(NamedTuple):
    """An adjective of the first and second declensions: its stem, and its forms with an ending of their own."""
    stem: str
    forms_with_an_ending_of_their_own: Mapping[_Inflection, str] = MappingProxyType({})
    has_a_short_genitive_plural: bool = False


def _with_a_genitive_in_ius_and_a_dative_in_i(stem: str) -> Dict[_Inflection, str]:
    return {_Inflection(_Number.SINGULAR, case, gender): stem + ending
            for case, ending in ((_Case.GENITIVE, 'īus'), (_Case.DATIVE, 'ī')) for gender in _Gender}


_UNUS = _Adjective('ūn', _with_a_genitive_in_ius_and_a_dative_in_i('ūn'))
_ALTER = _Adjective('alter', {_Inflection(_Number.SINGULAR, _Case.NOMINATIVE, _Gender.MASCULINE): 'alter',
                              **_with_a_genitive_in_ius_and_a_dative_in_i('alter')})
_MASCULINE_FEMININE_AND_NEUTER_FORMS_BY_CASE_OF_TWO_AND_THREE: Dict[int, Dict[_Case, Tuple[Tuple[str, ...], ...]]] = {
    2: {
        _Case.NOMINATIVE: (('duo',), ('duae',), ('duo',)),
        _Case.GENITIVE: (('duōrum', 'duum'), ('duārum',), ('duōrum', 'duum')),
        _Case.DATIVE: (('duōbus',), ('duābus',), ('duōbus',)),
        _Case.ACCUSATIVE: (('duōs', 'duo'), ('duās',), ('duo',)),
        _Case.ABLATIVE: (('duōbus',), ('duābus',), ('duōbus',)),
    },
    3: {
        _Case.NOMINATIVE: (('trēs',), ('trēs',), ('tria',)),
        _Case.GENITIVE: (('trium',), ('trium',), ('trium',)),
        _Case.DATIVE: (('tribus',), ('tribus',), ('tribus',)),
        _Case.ACCUSATIVE: (('trēs', 'trīs'), ('trēs', 'trīs'), ('tria',)),
        _Case.ABLATIVE: (('tribus',), ('tribus',), ('tribus',)),
    },
}
_CARDINALS_WITHOUT_CASES_BY_UNIT = {4: 'quattuor', 5: 'quīnque', 6: 'sex', 7: 'septem', 8: 'octō', 9: 'novem'}
_TEN = 'decem'
_ORDINALS_BY_UNIT: Dict[int, Tuple[_Adjective, ...]] = {
    1: (_Adjective('prīm'),), 2: (_Adjective('secund'), _ALTER), 3: (_Adjective('terti'),),
    4: (_Adjective('quārt'),), 5: (_Adjective('quīnt'),), 6: (_Adjective('sext'),), 7: (_Adjective('septim'),),
    8: (_Adjective('octāv'),), 9: (_Adjective('nōn'),)}
_TENTH = _Adjective('decim')
_STEMS_OF_THE_DISTRIBUTIVES_WITH_A_SHORT_GENITIVE_PLURAL_BY_UNIT: Dict[int, Tuple[str, ...]] = {
    2: ('bīn',), 3: ('tern', 'trīn'), 4: ('quatern',), 5: ('quīn',), 6: ('sēn',), 7: ('septēn',), 8: ('octōn',),
    9: ('novēn',)}
_ONE_EACH_WITHOUT_A_SHORT_GENITIVE_PLURAL = _Adjective('singul')
_STEM_OF_TEN_EACH = 'dēn'
_ADVERBS_BELOW_FIVE_BY_UNIT = {1: 'semel', 2: 'bis', 3: 'ter', 4: 'quater'}
_FIRST_PARTS_OF_THE_TEENS_BY_UNIT = {1: 'ūn', 2: 'duo', 3: 'tre', 4: 'quattuor', 5: 'quīn', 6: 'sē', 7: 'septen',
                                     8: 'octō', 9: 'noven'}
_SECOND_PART_OF_A_CARDINAL_OF_THE_TEENS = 'decim'
_OTHER_CARDINALS_OF_THE_TEENS_BY_UNIT = {6: 'sexdecim'}
_FIRST_UNIT_OF_THE_TEENS_WRITTEN_AS_THEIR_UNIT_AND_TEN = 3
_LAST_UNIT_OF_THE_ADVERBS_WITH_THE_FIRST_PART_OF_THE_TEENS = 6
_ADVERBS_JOINED_TO_TEN_TIMES_IN_ONE_WORD_BY_UNIT = {3: 'ter', 4: 'quater', 7: 'septiēs'}
_UNITS_WHOSE_ADVERB_MULTIPLIES_THE_NEXT_ONE = range(2, 10)
_TENS_WHOSE_ADVERB_A_UNIT_S_MULTIPLIES = range(2, 10)
_FIRST_PARTS_OF_A_NUMBER_TAKEN_FROM_THE_NEXT_TEN_BY_UNIT = {8: 'duodē', 9: 'ūndē'}
_STEMS_OF_THE_TENS = {2: 'vīc', 3: 'trīc', 4: 'quadrāg', 5: 'quīnquāg', 6: 'sexāg', 7: 'septuāg', 8: 'octōg',
                      9: 'nōnāg'}
_CARDINALS_OF_THE_TENS_WITH_A_STEM_OF_THEIR_OWN = {2: 'vīgintī', 3: 'trīgintā'}
_ENDING_OF_A_CARDINAL_OF_THE_TENS = 'intā'
_OTHER_STEMS_OF_THE_ORDINALS_OF_THE_TENS = {2: 'vīg'}
_STEMS_OF_THE_HUNDREDS = {1: 'cent', 2: 'ducent', 3: 'trecent', 4: 'quadringent', 5: 'quīngent', 6: 'sescent',
                          7: 'septingent', 8: 'octingent', 9: 'nōngent'}
_OTHER_STEMS_OF_THE_HUNDREDS = {6: 'sexcent'}
_ONE_HUNDRED = 'centum'
_PART_OF_A_STEM_OF_THE_HUNDREDS_THAT_THEIR_DISTRIBUTIVES_DROP = 'ent'
_ONE_THOUSAND = 'mīlle'
_STEMS_OF_THE_THOUSANDS = ('mīl', 'mīll')
_ENDING_OF_THE_THOUSANDS_BY_CASE = {_Case.NOMINATIVE: 'ia', _Case.GENITIVE: 'ium', _Case.DATIVE: 'ibus',
                                    _Case.ACCUSATIVE: 'ia', _Case.ABLATIVE: 'ibus'}
_STEM_OF_THE_THOUSANDTH_AND_OF_A_THOUSAND_EACH = 'mīll'
_STEMS_OF_A_THOUSAND_TIMES = ('mīl', 'mīll')
_SUFFIXES_OF_AN_ORDINAL_FROM_TWENTY_ON = ('ēnsim', 'ēsim')
_SUFFIX_OF_A_DISTRIBUTIVE_FROM_TWENTY_ON = 'ēn'
_SUFFIXES_OF_AN_ADVERB_FROM_FIVE_ON = ('iēns', 'iēs')
_ENDING_THAT_A_CARDINAL_DROPS_BEFORE_THE_SUFFIX_OF_ITS_ADVERB = re.compile('(?:em|e|ō)$')


def forms_of(value: int, kind: Kind) -> FrozenSet[str]:
    """Returns every form of a number's words of one kind, each a run of words in small letters with macrons."""
    if not _has_words_of(kind, value):
        raise ValueError(f'The rules give no {kind.value} for {value}.')
    return frozenset(itertools.chain.from_iterable(words.of(value) for words in _WORDS_IN_EVERY_INFLECTION[kind]))


def is_a_form_of(words: str, value: int) -> bool:
    """Returns whether a word, or a run of words with single spaces, is a form of a number's words of any kind."""
    kinds_with_words = [kind for kind in Kind if _has_words_of(kind, value)]
    if not kinds_with_words:
        raise ValueError(f'The rules give no words for {value}.')
    return any(unicodedata.normalize('NFC', words) in forms_of(value, kind) for kind in kinds_with_words)


def _has_words_of(kind: Kind, value: int) -> bool:
    # No grammar has an adverb for thousands with a rest
    has_words_below_a_million = 0 < value < _ONE_MILLION and (kind is not Kind.ADVERB or value < 1_000
                                                              or value % 1_000 == 0)
    # No grammar has a word for a rest after a million's hundred thousands, or after an adverb's thousands of thousands
    has_words_from_a_million_on = value >= _ONE_MILLION and (
        _is_a_count_of_hundred_thousands_with_an_adverb(value)
        or kind is Kind.ADVERB and _is_a_count_of_thousands_with_an_adverb(value))
    return has_words_below_a_million or has_words_from_a_million_on


def _is_a_count_of_hundred_thousands_with_an_adverb(value: int) -> bool:
    return value % _ONE_HUNDRED_THOUSAND == 0 and _has_words_of(Kind.ADVERB, value // _ONE_HUNDRED_THOUSAND)


def _is_a_count_of_thousands_with_an_adverb(value: int) -> bool:
    return value % 1_000 == 0 and _has_words_of(Kind.ADVERB, value // 1_000)


def _in_a_row(*words_of_each_place: Iterable[str]) -> Set[str]:
    """Returns every run of words with one of each place's words, in the places' order."""
    return {' '.join(run) for run in itertools.product(*words_of_each_place)}


def _joined_by_a_conjunction(words_before: Iterable[str], words_after: Iterable[str]) -> Set[str]:
    return {f'{before} {conjunction} {after}' for before, after in itertools.product(words_before, words_after)
            for conjunction in _conjunctions_before(after)}


def _conjunctions_before(word: str) -> Tuple[str, ...]:
    return _CONJUNCTIONS_BEFORE_ANY_WORD + (() if word[0] in _VOWELS else (_CONJUNCTION_BEFORE_A_CONSONANT_ALONE,))


def _declined(adjective: _Adjective, inflection: _Inflection) -> Set[str]:
    form = (adjective.forms_with_an_ending_of_their_own[inflection]
            if inflection in adjective.forms_with_an_ending_of_their_own
            else adjective.stem + _ENDING_OF_THE_FIRST_AND_SECOND_DECLENSIONS_BY_INFLECTION[inflection])
    is_a_genitive_plural_outside_the_feminine = (inflection.number is _Number.PLURAL
                                                 and inflection.case is _Case.GENITIVE
                                                 and inflection.gender is not _Gender.FEMININE)
    return {form} | ({adjective.stem + _SHORT_ENDING_OF_THE_GENITIVE_PLURAL}
                     if adjective.has_a_short_genitive_plural and is_a_genitive_plural_outside_the_feminine else set())


def _thousands_in(case: _Case) -> Set[str]:
    return {stem + _ENDING_OF_THE_THOUSANDS_BY_CASE[case] for stem in _STEMS_OF_THE_THOUSANDS}


def _adverbs_from_five_on(stem: str) -> Set[str]:
    return {stem + suffix for suffix in _SUFFIXES_OF_AN_ADVERB_FROM_FIVE_ON}


def _stem_of_the_adverb_of(cardinal: str) -> str:
    return _ENDING_THAT_A_CARDINAL_DROPS_BEFORE_THE_SUFFIX_OF_ITS_ADVERB.sub('', cardinal)


_A_HUNDRED_TIMES = _adverbs_from_five_on(_STEMS_OF_THE_HUNDREDS[1])


def _every_stem_of_the_hundreds(hundreds: int) -> Tuple[str, ...]:
    other_stems = (_OTHER_STEMS_OF_THE_HUNDREDS[hundreds],) if hundreds in _OTHER_STEMS_OF_THE_HUNDREDS else ()
    return (_STEMS_OF_THE_HUNDREDS[hundreds],) + other_stems


def _united(sets_of_words: Iterable[Set[str]]) -> Set[str]:
    return set(itertools.chain.from_iterable(sets_of_words))


def _of_one_word(words: Iterable[str]) -> Set[str]:
    return {word for word in words if ' ' not in word}


class _NumberWords(abc.ABC):
    """One kind's words for each part of a number, with the rules that join the parts into the number's words."""
    _takes_a_unit_before_a_ten_without_a_conjunction = True

    def of(self, value: int) -> Set[str]:
        return self._from_a_million_on(value) if value >= _ONE_MILLION else self._below_a_million(value)

    def _from_a_million_on(self, value: int) -> Set[str]:
        return self._as_a_count_of_hundred_thousands(value // _ONE_HUNDRED_THOUSAND)

    def _below_a_million(self, value: int) -> Set[str]:
        thousands, below_a_thousand = divmod(value, 1_000)
        hundreds, below_a_hundred = divmod(below_a_thousand, 100)
        parts_from_the_highest: List[Set[str]] = []
        if thousands:
            parts_from_the_highest.append(self._thousands(thousands))
        if hundreds:
            parts_from_the_highest.append(self._hundred(hundreds))
        if below_a_hundred:
            parts_from_the_highest.append(
                self._below_a_hundred(below_a_hundred, is_the_whole_number=not parts_from_the_highest))
        return self._in_one_number(parts_from_the_highest)

    def _in_one_number(self, parts_from_the_highest: List[Set[str]]) -> Set[str]:
        without_a_conjunction = _in_a_row(*parts_from_the_highest)
        with_a_conjunction_after_the_highest_part = (
            _joined_by_a_conjunction(parts_from_the_highest[0], _in_a_row(*parts_from_the_highest[1:]))
            if len(parts_from_the_highest) > 1 else set())
        with_the_lower_of_two_words_first = (
            _joined_by_a_conjunction(*(_of_one_word(part) for part in reversed(parts_from_the_highest)))
            if len(parts_from_the_highest) == 2 else set())
        return without_a_conjunction | with_a_conjunction_after_the_highest_part | with_the_lower_of_two_words_first

    def _below_a_hundred(self, value: int, *, is_the_whole_number: bool) -> Set[str]:
        tens, unit = divmod(value, 10)
        if unit == 0:
            words = self._ten(tens)
        elif tens == 0:
            words = self._unit(unit)
        elif tens == 1:
            words = (self._teen(unit, is_the_whole_number=is_the_whole_number)
                     | self._taken_from_the_next_ten(tens, unit))
        else:
            words = (self._ten_and_then_unit(tens, unit, is_the_whole_number=is_the_whole_number)
                     | self._unit_and_then_ten(tens, unit, is_the_whole_number=is_the_whole_number)
                     | self._taken_from_the_next_ten(tens, unit))
        return words

    def _ten_and_then_unit(self, tens: int, unit: int, *, is_the_whole_number: bool) -> Set[str]:
        # After a higher part, a conjunction stands at most right after the highest one
        return (_in_a_row(self._ten(tens), self._unit(unit))
                | (_joined_by_a_conjunction(self._ten(tens), self._unit(unit)) if is_the_whole_number else set()))

    def _unit_and_then_ten(self, tens: int, unit: int, *, is_the_whole_number: bool) -> Set[str]:
        unit_before_a_ten = self._unit_before_a_ten(unit)
        without_a_conjunction = (_in_a_row(unit_before_a_ten, self._ten(tens))
                                 if self._takes_a_unit_before_a_ten_without_a_conjunction else set())
        # After a higher part, each part stands before the lower ones
        return (_joined_by_a_conjunction(unit_before_a_ten, self._ten(tens)) | without_a_conjunction
                if is_the_whole_number else set())

    def _taken_from_the_next_ten(self, tens: int, unit: int) -> Set[str]:
        # Two are never taken from a hundred: no text has duodēcentum
        next_ten = self._ten(tens + 1) if tens < 9 else self._hundred(1) if unit == 9 else set()
        return ({_FIRST_PARTS_OF_A_NUMBER_TAKEN_FROM_THE_NEXT_TEN_BY_UNIT[unit] + word for word in next_ten}
                if unit in _FIRST_PARTS_OF_A_NUMBER_TAKEN_FROM_THE_NEXT_TEN_BY_UNIT else set())

    def _unit_before_a_ten(self, unit: int) -> Set[str]:
        return self._unit(unit)

    @abc.abstractmethod
    def _unit(self, unit: int) -> Set[str]:
        ...

    @abc.abstractmethod
    def _ten(self, tens: int) -> Set[str]:
        ...

    @abc.abstractmethod
    def _teen(self, unit: int, *, is_the_whole_number: bool) -> Set[str]:
        ...

    @abc.abstractmethod
    def _hundred(self, hundreds: int) -> Set[str]:
        ...

    @abc.abstractmethod
    def _thousands(self, thousands: int) -> Set[str]:
        ...

    @abc.abstractmethod
    def _as_a_count_of_hundred_thousands(self, hundreds_of_thousands: int) -> Set[str]:
        ...


class _Adverbs(_NumberWords):
    # An adverb right before a higher one multiplies it: bis vīciēs is forty times
    _takes_a_unit_before_a_ten_without_a_conjunction = False

    def _below_a_million(self, value: int) -> Set[str]:
        return super()._below_a_million(value) | self._tens_multiplied_by_a_unit(value)

    def _tens_multiplied_by_a_unit(self, value: int) -> Set[str]:
        return _united(_in_a_row(self._unit(unit), self._ten(tens))
                       for unit, tens in itertools.product(_UNITS_WHOSE_ADVERB_MULTIPLIES_THE_NEXT_ONE,
                                                           _TENS_WHOSE_ADVERB_A_UNIT_S_MULTIPLIES)
                       if unit * tens * 10 == value)

    def _from_a_million_on(self, value: int) -> Set[str]:
        as_a_count_of_hundred_thousands = (super()._from_a_million_on(value)
                                           if _is_a_count_of_hundred_thousands_with_an_adverb(value) else set())
        as_a_count_of_thousands = (self._thousands(value // 1_000)
                                   if _is_a_count_of_thousands_with_an_adverb(value) else set())
        return as_a_count_of_hundred_thousands | as_a_count_of_thousands

    def _unit(self, unit: int) -> Set[str]:
        return ({_ADVERBS_BELOW_FIVE_BY_UNIT[unit]} if unit in _ADVERBS_BELOW_FIVE_BY_UNIT
                else _adverbs_from_five_on(_stem_of_the_adverb_of(_CARDINALS_WITHOUT_CASES_BY_UNIT[unit])))

    def _ten(self, tens: int) -> Set[str]:
        return _adverbs_from_five_on(_stem_of_the_adverb_of(_TEN) if tens == 1 else _STEMS_OF_THE_TENS[tens])

    def _teen(self, unit: int, *, is_the_whole_number: bool) -> Set[str]:
        ten_times = self._ten(1)
        with_the_first_part_of_the_teens = (
            {_FIRST_PARTS_OF_THE_TEENS_BY_UNIT[unit] + word for word in ten_times}
            if unit <= _LAST_UNIT_OF_THE_ADVERBS_WITH_THE_FIRST_PART_OF_THE_TEENS else set())
        unit_and_ten = (_in_a_row(self._unit(unit), ten_times)
                        | self._ten_and_then_unit(1, unit, is_the_whole_number=is_the_whole_number)
                        if unit >= _FIRST_UNIT_OF_THE_TEENS_WRITTEN_AS_THEIR_UNIT_AND_TEN else set())
        unit_and_ten_in_one_word = (
            {_ADVERBS_JOINED_TO_TEN_TIMES_IN_ONE_WORD_BY_UNIT[unit] + word for word in ten_times}
            if unit in _ADVERBS_JOINED_TO_TEN_TIMES_IN_ONE_WORD_BY_UNIT else set())
        return with_the_first_part_of_the_teens | unit_and_ten | unit_and_ten_in_one_word

    def _hundred(self, hundreds: int) -> Set[str]:
        return _united(_adverbs_from_five_on(stem) for stem in _every_stem_of_the_hundreds(hundreds))

    def _thousands(self, thousands: int) -> Set[str]:
        a_thousand_times = _united(_adverbs_from_five_on(stem) for stem in _STEMS_OF_A_THOUSAND_TIMES)
        return a_thousand_times if thousands == 1 else _in_a_row(self.of(thousands), a_thousand_times)

    def _as_a_count_of_hundred_thousands(self, hundreds_of_thousands: int) -> Set[str]:
        return _in_a_row(self.of(hundreds_of_thousands), _A_HUNDRED_TIMES, self._thousands(1))


_ADVERBS = _Adverbs()


class _DeclinedNumberWords(_NumberWords, abc.ABC):
    def __init__(self, inflection: _Inflection):
        self._inflection = inflection

    def _in_the_plural(self) -> _Inflection:
        return self._inflection._replace(number=_Number.PLURAL)

    def _of_a_count_of_thousands(self) -> _Inflection:
        return _Inflection(_Number.PLURAL, self._inflection.case, _Gender.NEUTER)


class _Cardinals(_DeclinedNumberWords):
    def of(self, value: int) -> Set[str]:
        hundreds_of_thousands, rest = divmod(value, _ONE_HUNDRED_THOUSAND)
        if value == 1:
            # One has a plural when it stands alone: ūna castra
            words = _declined(_UNUS, self._inflection)
        elif _ONE_HUNDRED_THOUSAND < value < _ONE_MILLION and rest == 0:
            # Pliny counts hundred thousands with an adverb below a million too: septiēs for 700,000
            words = super().of(value) | self._as_a_count_of_hundred_thousands(hundreds_of_thousands)
        else:
            words = super().of(value)
        return words

    def _unit(self, unit: int) -> Set[str]:
        forms_by_case = _MASCULINE_FEMININE_AND_NEUTER_FORMS_BY_CASE_OF_TWO_AND_THREE
        if unit == 1:
            words = _declined(_UNUS, self._inflection._replace(number=_Number.SINGULAR))
        elif unit in forms_by_case:
            words = set(dict(zip(_Gender, forms_by_case[unit][self._inflection.case]))[self._inflection.gender])
        else:
            words = {_CARDINALS_WITHOUT_CASES_BY_UNIT[unit]}
        return words

    def _ten(self, tens: int) -> Set[str]:
        if tens == 1:
            ten = _TEN
        elif tens in _CARDINALS_OF_THE_TENS_WITH_A_STEM_OF_THEIR_OWN:
            ten = _CARDINALS_OF_THE_TENS_WITH_A_STEM_OF_THEIR_OWN[tens]
        else:
            ten = _STEMS_OF_THE_TENS[tens] + _ENDING_OF_A_CARDINAL_OF_THE_TENS
        return {ten}

    def _teen(self, unit: int, *, is_the_whole_number: bool) -> Set[str]:
        in_one_word = {_FIRST_PARTS_OF_THE_TEENS_BY_UNIT[unit] + _SECOND_PART_OF_A_CARDINAL_OF_THE_TEENS}
        other_cardinal = ({_OTHER_CARDINALS_OF_THE_TEENS_BY_UNIT[unit]}
                          if unit in _OTHER_CARDINALS_OF_THE_TEENS_BY_UNIT else set())
        return in_one_word | other_cardinal | self._ten_and_then_unit(1, unit, is_the_whole_number=is_the_whole_number)

    def _hundred(self, hundreds: int) -> Set[str]:
        return ({_ONE_HUNDRED} if hundreds == 1
                else _united(_declined(_Adjective(stem, has_a_short_genitive_plural=True), self._in_the_plural())
                             for stem in _every_stem_of_the_hundreds(hundreds)))

    def _thousands(self, thousands: int) -> Set[str]:
        return {_ONE_THOUSAND} if thousands == 1 else self._thousands_with_a_count(thousands)

    def _thousands_with_a_count(self, thousands: int) -> Set[str]:
        cardinals_and_distributives = (_Cardinals(self._of_a_count_of_thousands()).of(thousands)
                                       | _Distributives(self._of_a_count_of_thousands()).of(thousands))
        with_an_adverb_before_a_thousand_in_poetry = _in_a_row(_ADVERBS.of(thousands), {_ONE_THOUSAND})
        return (_in_a_row(cardinals_and_distributives, _thousands_in(self._inflection.case))
                | with_an_adverb_before_a_thousand_in_poetry)

    def _as_a_count_of_hundred_thousands(self, hundreds_of_thousands: int) -> Set[str]:
        adverbs_of_the_count = _ADVERBS.of(hundreds_of_thousands)
        a_hundred_thousand = _in_a_row(_Distributives(self._of_a_count_of_thousands()).of(100) | {_ONE_HUNDRED},
                                       _thousands_in(self._inflection.case))
        # The hundred thousand is often left out after its adverb: deciēs sēstertium
        return adverbs_of_the_count | _in_a_row(adverbs_of_the_count, a_hundred_thousand)


class _Ordinals(_DeclinedNumberWords):
    def _unit(self, unit: int) -> Set[str]:
        return _united(_declined(ordinal, self._inflection) for ordinal in _ORDINALS_BY_UNIT[unit])

    def _unit_before_a_ten(self, unit: int) -> Set[str]:
        return _declined(_UNUS, self._inflection) if unit == 1 else self._unit(unit)

    def _ten(self, tens: int) -> Set[str]:
        other_stems = ((_OTHER_STEMS_OF_THE_ORDINALS_OF_THE_TENS[tens],)
                       if tens in _OTHER_STEMS_OF_THE_ORDINALS_OF_THE_TENS else ())
        return (_declined(_TENTH, self._inflection) if tens == 1
                else _united(self._from_twenty_on(stem) for stem in (_STEMS_OF_THE_TENS[tens],) + other_stems))

    def _teen(self, unit: int, *, is_the_whole_number: bool) -> Set[str]:
        tenth = self._ten(1)
        return ((_in_a_row(self._unit(unit), tenth)
                 | self._ten_and_then_unit(1, unit, is_the_whole_number=is_the_whole_number))
                if unit >= _FIRST_UNIT_OF_THE_TEENS_WRITTEN_AS_THEIR_UNIT_AND_TEN
                else {_FIRST_PARTS_OF_THE_TEENS_BY_UNIT[unit] + word for word in tenth})

    def _hundred(self, hundreds: int) -> Set[str]:
        return _united(self._from_twenty_on(stem) for stem in _every_stem_of_the_hundreds(hundreds))

    def _thousands(self, thousands: int) -> Set[str]:
        thousandth = self._from_twenty_on(_STEM_OF_THE_THOUSANDTH_AND_OF_A_THOUSAND_EACH)
        return thousandth if thousands == 1 else _in_a_row(_ADVERBS.of(thousands), thousandth)

    def _as_a_count_of_hundred_thousands(self, hundreds_of_thousands: int) -> Set[str]:
        return _in_a_row(_ADVERBS.of(hundreds_of_thousands), _A_HUNDRED_TIMES, self._thousands(1))

    def _from_twenty_on(self, stem: str) -> Set[str]:
        return _united(_declined(_Adjective(stem + suffix), self._inflection)
                       for suffix in _SUFFIXES_OF_AN_ORDINAL_FROM_TWENTY_ON)


class _Distributives(_DeclinedNumberWords):
    def _unit(self, unit: int) -> Set[str]:
        return (_declined(_ONE_EACH_WITHOUT_A_SHORT_GENITIVE_PLURAL, self._in_the_plural()) if unit == 1
                else _united(self._with_a_short_genitive_plural(stem)
                             for stem in _STEMS_OF_THE_DISTRIBUTIVES_WITH_A_SHORT_GENITIVE_PLURAL_BY_UNIT[unit]))

    def _ten(self, tens: int) -> Set[str]:
        return self._with_a_short_genitive_plural(
            _STEM_OF_TEN_EACH if tens == 1 else _STEMS_OF_THE_TENS[tens] + _SUFFIX_OF_A_DISTRIBUTIVE_FROM_TWENTY_ON)

    def _teen(self, unit: int, *, is_the_whole_number: bool) -> Set[str]:
        ten_each = self._ten(1)
        return (_in_a_row(self._unit(unit), ten_each) if unit >= _FIRST_UNIT_OF_THE_TEENS_WRITTEN_AS_THEIR_UNIT_AND_TEN
                else {_FIRST_PARTS_OF_THE_TEENS_BY_UNIT[unit] + word for word in ten_each})

    def _hundred(self, hundreds: int) -> Set[str]:
        return _united(self._hundred_each(stem, drops_a_part_of_the_stem=hundreds > 1)
                       for stem in _every_stem_of_the_hundreds(hundreds))

    def _hundred_each(self, stem_of_the_hundred: str, *, drops_a_part_of_the_stem: bool) -> Set[str]:
        stem = (stem_of_the_hundred.removesuffix(_PART_OF_A_STEM_OF_THE_HUNDREDS_THAT_THEIR_DISTRIBUTIVES_DROP)
                if drops_a_part_of_the_stem else stem_of_the_hundred)
        return self._with_a_short_genitive_plural(stem + _SUFFIX_OF_A_DISTRIBUTIVE_FROM_TWENTY_ON)

    def _thousands(self, thousands: int) -> Set[str]:
        a_thousand_each_in_one_word = (self._with_a_short_genitive_plural(
            _STEM_OF_THE_THOUSANDTH_AND_OF_A_THOUSAND_EACH + _SUFFIX_OF_A_DISTRIBUTIVE_FROM_TWENTY_ON)
                                       if thousands == 1 else set())
        return a_thousand_each_in_one_word | _in_a_row(_Distributives(self._of_a_count_of_thousands()).of(thousands),
                                                       _thousands_in(self._inflection.case))

    def _as_a_count_of_hundred_thousands(self, hundreds_of_thousands: int) -> Set[str]:
        return _in_a_row(_ADVERBS.of(hundreds_of_thousands), _Distributives(self._of_a_count_of_thousands()).of(100),
                         _thousands_in(self._inflection.case))

    def _with_a_short_genitive_plural(self, stem: str) -> Set[str]:
        return _declined(_Adjective(stem, has_a_short_genitive_plural=True), self._in_the_plural())


_WORDS_IN_EVERY_INFLECTION: Dict[Kind, List[_NumberWords]] = {
    Kind.CARDINAL: [_Cardinals(inflection) for inflection in _EVERY_INFLECTION],
    Kind.ORDINAL: [_Ordinals(inflection) for inflection in _EVERY_INFLECTION],
    Kind.DISTRIBUTIVE: [_Distributives(inflection) for inflection in _EVERY_INFLECTION
                        if inflection.number is _Number.PLURAL],
    Kind.ADVERB: [_ADVERBS],
}
