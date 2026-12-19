import pytest

from latin_numerals import Token, value_of

OVERLINE_ON_THE_FIRST_SEVEN = 0b1111111
OVERLINE_ON_THE_THREE_AFTER_THE_FIRST_SEVEN = 0b1110000000


@pytest.mark.parametrize('token, value', [
    pytest.param(Token('CCLXXXVI'), 286, id='in capitals'),
    pytest.param(Token('Lx'), 60, id='with a capital first'),
    pytest.param(Token('vi'), 6, id='a spelling that a Latin word has too'),
    pytest.param(Token('ciↄ ciↄ ciↄ', is_tagged_as_a_numeral=True), 3_000, id='in printed groups under a tag'),
    pytest.param(Token('x̅x̅x̅v̅'), 35_000, id='with an overline typed after each letter'),
    pytest.param(Token('ii', overline_bit_mask=0b11), 2_000, id='overlined by the mask'),
    pytest.param(Token('∞cc', overline_bit_mask=0b111, is_tagged_as_a_numeral=True), 1_200_000,
                 id='overlined thousands'),
    pytest.param(Token('xxxviiidccc', overline_bit_mask=OVERLINE_ON_THE_FIRST_SEVEN), 38_800,
                 id='overlined thousands before the rest'),
    pytest.param(Token('ccciↄↄↄxxx', overline_bit_mask=OVERLINE_ON_THE_THREE_AFTER_THE_FIRST_SEVEN), 130_000,
                 id='overlined thousands after the hundred thousands'),
    pytest.param(Token('ccciↄↄↄxxxdc', overline_bit_mask=OVERLINE_ON_THE_THREE_AFTER_THE_FIRST_SEVEN), 130_600,
                 id='overlined thousands between the hundred thousands and the rest'),
    pytest.param(Token('XIII', box_bit_mask=0b1111), 1_300_000, id='in a box'),
    pytest.param(Token('XIII', overline_bit_mask=0b1111, box_bit_mask=0b1111), 1_300_000,
                 id='in a box whose top is typed as an overline'),
    pytest.param(Token('I', is_alone_in_a_heading=True), 1, id='alone in a heading'),
])
def test_the_value_of_a_numeral_with_its_marks(token, value):
    assert value_of(token) == value


@pytest.mark.parametrize('token', [
    pytest.param(Token('vix'), id='a Latin word'),
    pytest.param(Token('Vll'), id='letters that spell no numeral'),
    pytest.param(Token('IIS'), id='a numeral and its semis'),
    pytest.param(Token('S'), id='a semis alone'),
    pytest.param(Token(''), id='no character'),
    pytest.param(Token('†ciↄ†', is_tagged_as_a_numeral=True), id='a tagged numeral between daggers'),
    pytest.param(Token('CCXLVIII', overline_bit_mask=0b11111100), id='hundreds before overlined thousands'),
    pytest.param(Token('XIII', box_bit_mask=0b0111), id='a box around a part'),
])
def test_a_token_that_spells_no_numeral_with_its_marks_has_no_value(token):
    with pytest.raises(ValueError):
        value_of(token)
