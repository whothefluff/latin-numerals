import pytest

from latin_numerals import Recognition, Token, recognize

NUMERAL = Recognition.NUMERAL
NOT_A_NUMERAL = Recognition.NOT_A_NUMERAL
NUMERAL_OR_WORD = Recognition.NUMERAL_OR_WORD
UNRECOGNIZED_NUMERAL = Recognition.UNRECOGNIZED_NUMERAL
OVERLINE_ON_THE_FIRST_SEVEN = 0b1111111
OVERLINE_ON_THE_THREE_AFTER_THE_FIRST_SEVEN = 0b1110000000


def _recognition_of(token: Token) -> Recognition:
    return recognize([token])[0]


@pytest.mark.parametrize('spelling, recognition', [
    ('CCLXXXVI', NUMERAL),
    ('Lx', NUMERAL),
    ('XIIX', NUMERAL),
    ('vi', NUMERAL_OR_WORD),
    ('cvi', NUMERAL_OR_WORD),
    ('CI', NUMERAL_OR_WORD),
    ('CII', NUMERAL_OR_WORD),
    ('MII', NUMERAL_OR_WORD),
    ('lix', NUMERAL_OR_WORD),
    ('C', NUMERAL_OR_WORD),
    ('vix', NOT_A_NUMERAL),
    ('id', NOT_A_NUMERAL),
    ('civici', NOT_A_NUMERAL),
    ('vividi', NOT_A_NUMERAL),
    ('civim', NOT_A_NUMERAL),
    ('Caesar', NOT_A_NUMERAL),
    ('IIS', NUMERAL_OR_WORD),
    ('CIIS', NUMERAL_OR_WORD),
    ('DIVS', NUMERAL_OR_WORD),
    ('iis', NOT_A_NUMERAL),
    ('Iis', NOT_A_NUMERAL),
    ('is', NOT_A_NUMERAL),
    ('Vis', NOT_A_NUMERAL),
    ('CIVIS', NOT_A_NUMERAL),
    ('civis', NOT_A_NUMERAL),
    ('ILLIS', NOT_A_NUMERAL),
    ('CXIXS', UNRECOGNIZED_NUMERAL),
    ('VS', UNRECOGNIZED_NUMERAL),
    ('Vll', UNRECOGNIZED_NUMERAL),
    ('IIIDC', UNRECOGNIZED_NUMERAL),
    ('IƆXX', UNRECOGNIZED_NUMERAL),
    ('∞', NUMERAL),
    ('x̅x̅x̅v̅', NUMERAL),
    ('', NOT_A_NUMERAL),
])
def test_a_token_without_marks(spelling, recognition):
    assert _recognition_of(Token(spelling)) == recognition


@pytest.mark.parametrize('spelling, recognition', [
    ('vi', NUMERAL),
    ('CI', NUMERAL),
    ('CII', NUMERAL),
    ('MII', NUMERAL),
    ('ciↄ ciↄ ciↄ', NUMERAL),
    ('vix', UNRECOGNIZED_NUMERAL),
    ('civici', UNRECOGNIZED_NUMERAL),
    ('iis', UNRECOGNIZED_NUMERAL),
    ('iiis', UNRECOGNIZED_NUMERAL),
    ('IS', UNRECOGNIZED_NUMERAL),
    ('S', UNRECOGNIZED_NUMERAL),
    ('†ciↄ†', UNRECOGNIZED_NUMERAL),
    ('finis imperii propagavit', UNRECOGNIZED_NUMERAL),
    ('', UNRECOGNIZED_NUMERAL),
])
def test_a_token_tagged_as_a_numeral(spelling, recognition):
    assert _recognition_of(Token(spelling, is_tagged_as_a_numeral=True)) == recognition


@pytest.mark.parametrize('spelling, overline_bit_mask, recognition', [
    ('ii', 0b11, NUMERAL),
    ('xxxviiidccc', OVERLINE_ON_THE_FIRST_SEVEN, NUMERAL),
    ('ccciↄↄↄxxx', OVERLINE_ON_THE_THREE_AFTER_THE_FIRST_SEVEN, NUMERAL),
    ('ccciↄↄↄxxxdc', OVERLINE_ON_THE_THREE_AFTER_THE_FIRST_SEVEN, NUMERAL),
    ('ccciↄↄↄcxx', OVERLINE_ON_THE_THREE_AFTER_THE_FIRST_SEVEN, UNRECOGNIZED_NUMERAL),
    ('ccciↄↄↄxxxm', OVERLINE_ON_THE_THREE_AFTER_THE_FIRST_SEVEN, UNRECOGNIZED_NUMERAL),
    ('cciↄↄcciↄↄxx', 0b110000000000, UNRECOGNIZED_NUMERAL),
    ('xxdcxx', 0b110011, UNRECOGNIZED_NUMERAL),
    ('CCXLVIII', 0b11111100, UNRECOGNIZED_NUMERAL),
    ('IIIIstadium', 0b1111, UNRECOGNIZED_NUMERAL),
])
def test_an_overlined_token(spelling, overline_bit_mask, recognition):
    assert _recognition_of(Token(spelling, overline_bit_mask=overline_bit_mask)) == recognition


@pytest.mark.parametrize('box_bit_mask, recognition', [(0b1111, NUMERAL), (0b0111, UNRECOGNIZED_NUMERAL)])
def test_a_token_in_a_box(box_bit_mask, recognition):
    assert _recognition_of(Token('XIII', overline_bit_mask=0b1111, box_bit_mask=box_bit_mask)) == recognition


@pytest.mark.parametrize('spelling, recognition', [
    ('I', NUMERAL), ('CI', NUMERAL), ('CII', NUMERAL), ('MII', NUMERAL), ('vix', NOT_A_NUMERAL),
    ('IIS', NUMERAL_OR_WORD), ('ld', UNRECOGNIZED_NUMERAL),
])
def test_a_token_alone_in_a_heading(spelling, recognition):
    assert _recognition_of(Token(spelling, is_alone_in_a_heading=True)) == recognition


@pytest.mark.parametrize('tokens, place, recognition', [
    pytest.param([Token('sebi'), Token('bubuli'), Token('P'), Token('IIS')], 3, NUMERAL_OR_WORD,
                 id='the numeral in phi0836.phi002.perseus-lat4.xml:965'),
    pytest.param([Token('sebi'), Token('bubuli'), Token('P'), Token('IIS', is_tagged_as_a_numeral=True)], 3,
                 UNRECOGNIZED_NUMERAL, id='the same numeral under a <num>'),
    pytest.param([Token('sebi'), Token('bubuli'), Token('P'), Token('II'), Token('S')], 4, NUMERAL_OR_WORD,
                 id='the numeral apart in phi0836.phi002.perseus-lat6.xml:2040'),
    pytest.param([Token('DE'), Token('IIS'), Token('QVI'), Token('INFIMO'), Token('LOCO'), Token('NATI')], 1,
                 NUMERAL_OR_WORD, id='the pronoun in capitals in phi1038.phi001.perseus-lat1.xml:15728'),
    pytest.param([Token('de'), Token('iis'), Token('qui'), Token('infimo'), Token('loco'), Token('nati')], 1,
                 NOT_A_NUMERAL, id='the pronoun in small letters'),
    pytest.param([Token('ID'), Token('IVS'), Token('RATVMQVE'), Token('ESTO')], 1, NUMERAL_OR_WORD,
                 id='the noun in capitals in phi0474.phi056.perseus-lat2.xml:2499'),
    pytest.param([Token('colossum'), Token('fecit'), Token('CXIXS')], 2, UNRECOGNIZED_NUMERAL,
                 id='the numeral in phi0978.phi001.perseus-lat2.xml:75077'),
])
def test_a_numeral_and_its_semis(tokens, place, recognition):
    assert recognize(tokens)[place] == recognition


def test_an_s_after_a_numeral_may_be_its_half():
    in_tegulas_singulas_ii_s = [Token('in'), Token('tegulas'), Token('singulas'), Token('II'), Token('S')]
    assert recognize(in_tegulas_singulas_ii_s)[-1] == NUMERAL_OR_WORD


def test_an_s_after_a_tagged_numeral_may_be_its_half():
    assert recognize([Token('HS'), Token('iii', is_tagged_as_a_numeral=True), Token('S')])[-1] == NUMERAL_OR_WORD


def test_an_s_after_an_unrecognized_numeral_may_be_its_half():
    assert recognize([Token('capta'), Token('VCCC'), Token('S')])[-2:] == [UNRECOGNIZED_NUMERAL, NUMERAL_OR_WORD]


@pytest.mark.parametrize('before', [Token('XII'), Token('vi'), Token('VCCC'),
                                    Token('xii', is_tagged_as_a_numeral=True)], ids=lambda before: before.spelling)
@pytest.mark.parametrize('marked_s', [Token('S', is_tagged_as_a_numeral=True), Token('S', overline_bit_mask=1),
                                      Token('s', box_bit_mask=1)],
                         ids=['tagged', 'overlined', 'in a box'])
def test_a_marked_s_after_a_numeral_is_unrecognized(before, marked_s):
    assert recognize([before, marked_s])[-1] == UNRECOGNIZED_NUMERAL


@pytest.mark.parametrize('word', ['CICERO', 'is', 'Vis'])
def test_an_s_after_a_word_is_not_a_numeral(word):
    assert recognize([Token(word), Token('S')])[-1] == NOT_A_NUMERAL
