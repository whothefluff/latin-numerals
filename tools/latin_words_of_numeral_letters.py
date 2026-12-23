"""Writes latin_numerals/latin_words.py from Morpheus's analyses, the macronizer's lexicon and Lewis & Short's entries.

Usage: python3 -I tools/latin_words_of_numeral_letters.py <morpheus-alatius-xml> <macrons.txt> <lat.ls.perseus-eng2.xml>
       latin_numerals/latin_words.py
"""
import collections
import itertools
import os
import re
import subprocess
import sys
import tempfile
import unicodedata
from typing import Dict, Iterable, Iterator, List, Optional, Set, Tuple

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from latin_numerals.spellings import normalized, spellings_in_plain_letters, spells_a_numeral  # noqa: E402

NUMERAL_LETTERS = 'ivxlcdm'
SEMIS = 's'
LONGEST_STRING_OF_NUMERAL_LETTERS_FOR_MORPHEUS = 7
LINE_WIDTH = 120


def strings_for_morpheus() -> Iterator[str]:
    """Yields each spelling of a numeral in plain letters and each string of up to seven numeral letters, in lowercase,
    with and without an s after it."""
    strings = {spelling.lower() for spelling in spellings_in_plain_letters()}
    for length in range(1, LONGEST_STRING_OF_NUMERAL_LETTERS_FOR_MORPHEUS + 1):
        strings.update(map(''.join, itertools.product(NUMERAL_LETTERS, repeat=length)))
    for string in sorted(strings):
        yield string
        yield string + SEMIS


def forms_of(string: str) -> Iterator[str]:
    """Yields a string in lowercase and capitalized, with each v as v and as u."""
    places_of_v = [place for place, letter in enumerate(string) if letter == 'v']
    for letters_for_v in itertools.product('vu', repeat=len(places_of_v)):
        characters = list(string)
        for place, letter in zip(places_of_v, letters_for_v):
            characters[place] = letter
        form = ''.join(characters)
        yield form
        yield form.capitalize()


def analyses_of(xml_lines: Iterable[str]) -> Iterator[Tuple[str, List[str]]]:
    """Yields each form that Morpheus analyzes, with the headwords of its analyses."""
    word: List[str] = []
    for line in xml_lines:
        if line.startswith('<word>') or word:
            word.append(line)
        if line.startswith('</word>'):
            analysis = ''.join(word)
            word = []
            form, = re.findall(r'<form[^>]*>(.*?)</form>', analysis)
            yield form, re.findall(r'<hdwd[^>]*>(.*?)</hdwd>', analysis)


def analyses_of_morpheus(checkout: str) -> Iterator[Tuple[str, List[str]]]:
    with tempfile.NamedTemporaryFile('w', encoding='utf-8', suffix='.txt') as forms:
        for string in strings_for_morpheus():
            forms.writelines(form + '\n' for form in forms_of(string))
        forms.flush()
        with open(forms.name, encoding='utf-8') as forms_to_read:
            analyzer = subprocess.Popen([os.path.join(checkout, 'src', 'anal', 'morpheus'), '-L'], stdin=forms_to_read,
                                        stdout=subprocess.PIPE, encoding='utf-8',
                                        env={'MORPHLIB': os.path.join(checkout, 'stemlib')})
            assert analyzer.stdout is not None
            yield from analyses_of(analyzer.stdout)
            if analyzer.wait():
                sys.exit(f'Morpheus exited with {analyzer.returncode}')


def forms_and_lemmas_of_the_macronizer(path: str) -> Iterator[Tuple[str, List[str]]]:
    for line in open(path, encoding='utf-8'):
        form, _, lemma = line.split('\t')[:3]
        yield form, [lemma]


def keys_of_lewis_and_short(path: str) -> Iterator[Tuple[str, List[str]]]:
    # Unlike a key, an <orth> can be a piece of a word (mucc-, mill-)
    for key in re.findall(r'<entryFree[^>]*\bkey="([^"]+)"', open(path, encoding='utf-8').read()):
        yield key, [key]


def spelling_of(word: str) -> Optional[str]:
    """Returns a word's letters in lowercase with i for j and v for u, the way editions in capitals print them, or None
    for a word with other characters."""
    letters = ''.join(character for character in unicodedata.normalize('NFD', without_homograph_number(word))
                      if unicodedata.category(character) != 'Mn').lower()
    return letters.replace('j', 'i').replace('u', 'v') if re.fullmatch('[a-z]+', letters) else None


def without_homograph_number(word: str) -> str:
    return re.sub(r'#?\d+$', '', word)


def is_of_numeral_letters_with_or_without_a_semis(spelling: str) -> bool:
    # A letter alone is a numeral or a word by recognition's own rule
    return len(spelling) > 1 and re.fullmatch(f'[{NUMERAL_LETTERS}]+{SEMIS}?', spelling) is not None


def joined_in_order(lemmas: Set[str]) -> str:
    # Lemmas that differ in case alone (Dis, dis) would keep the set's order, which changes from run to run
    return ', '.join(sorted(lemmas, key=lambda lemma: (lemma.casefold(), lemma)))


def commit_of(path: str) -> str:
    directory = path if os.path.isdir(path) else os.path.dirname(os.path.abspath(path))
    return subprocess.run(['git', '-C', directory, 'rev-parse', '--short', 'HEAD'], capture_output=True,
                          encoding='utf-8', check=True).stdout.strip()


def lines_of_a_frozenset(words: List[str]) -> List[str]:
    lines, line = [], '   '
    for item in map(repr, words):
        if len(line) + len(item) + 2 > LINE_WIDTH:
            lines.append(line.rstrip())
            line = '   '
        line += f' {item},'
    return lines + [line.rstrip()]


def main(morpheus_checkout: str, macrons_path: str, lewis_and_short_path: str, output_path: str):
    lemmas_by_spelling: Dict[str, Set[str]] = collections.defaultdict(set)
    for word, lemmas in itertools.chain(analyses_of_morpheus(morpheus_checkout),
                                        forms_and_lemmas_of_the_macronizer(macrons_path),
                                        keys_of_lewis_and_short(lewis_and_short_path)):
        spelling = spelling_of(word)
        if spelling and is_of_numeral_letters_with_or_without_a_semis(spelling):
            lemmas_by_spelling[spelling].update(map(without_homograph_number, lemmas))
    spelled_like_numerals = sorted(spelling for spelling in lemmas_by_spelling
                                   if spells_a_numeral(normalized(spelling)))
    spelling_no_numeral = sorted(set(lemmas_by_spelling) - set(spelled_like_numerals))
    with open(output_path, 'w', encoding='utf-8') as output:
        output.write('"""Latin words of numeral letters, with or without an s after them, '
                     'by whether a numeral spells them too."""\n')
        output.write('from typing import Dict, FrozenSet\n\n')
        output.write(f'# Written by tools/latin_words_of_numeral_letters.py from morpheus-alatius-xml\'s analyses at '
                     f'{commit_of(morpheus_checkout)},\n# latin-macronizer\'s macrons.txt at {commit_of(macrons_path)} '
                     f'and the Lewis & Short of python-latin-sources-processor at {commit_of(lewis_and_short_path)}\n')
        output.write('LEMMAS_OF_LATIN_WORDS_SPELLED_LIKE_NUMERALS: Dict[str, str] = {\n')
        output.writelines(f'    {spelling!r}: {joined_in_order(lemmas_by_spelling[spelling])!r},\n'
                          for spelling in spelled_like_numerals)
        output.write('}\n')
        output.write('LATIN_WORDS_OF_NUMERAL_LETTERS_THAT_SPELL_NO_NUMERAL: FrozenSet[str] = frozenset({\n')
        output.write('\n'.join(lines_of_a_frozenset(spelling_no_numeral)) + '\n')
        output.write('})\n')


if __name__ == '__main__':
    main(*sys.argv[1:5])
