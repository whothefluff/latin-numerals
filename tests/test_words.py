import unicodedata

import pytest

from latin_numerals import Kind, forms_of, is_a_form_of

CARDINAL = Kind.CARDINAL
ORDINAL = Kind.ORDINAL
DISTRIBUTIVE = Kind.DISTRIBUTIVE
ADVERB = Kind.ADVERB


@pytest.mark.parametrize('value, kind, forms', [
    (1, CARDINAL, {'ūnus', 'ūna', 'ūnum', 'ūnīus', 'ūnī', 'ūnam', 'ūnō', 'ūnā',
                   'ūnae', 'ūnōrum', 'ūnārum', 'ūnīs', 'ūnōs', 'ūnās'}),
    (2, CARDINAL, {'duo', 'duae', 'duōrum', 'duum', 'duārum', 'duōbus', 'duābus', 'duōs', 'duās'}),
    (3, CARDINAL, {'trēs', 'tria', 'trium', 'tribus', 'trīs'}),
    (4, CARDINAL, {'quattuor'}),
    (16, CARDINAL, {'sēdecim', 'sexdecim', 'decem sex', 'decem et sex', 'decem atque sex', 'decem ac sex'}),
    (18, CARDINAL, {'duodēvīgintī', 'octōdecim', 'decem octō', 'decem et octō', 'decem atque octō'}),
    (19, CARDINAL, {'ūndēvīgintī', 'novendecim', 'decem novem', 'decem et novem', 'decem atque novem',
                    'decem ac novem'}),
    (28, CARDINAL, {'duodētrīgintā', 'vīgintī octō', 'vīgintī et octō', 'vīgintī atque octō', 'octō et vīgintī',
                    'octō atque vīgintī', 'octō ac vīgintī', 'octō vīgintī'}),
    (98, CARDINAL, {'nōnāgintā octō', 'nōnāgintā et octō', 'nōnāgintā atque octō', 'octō et nōnāgintā',
                    'octō atque nōnāgintā', 'octō ac nōnāgintā', 'octō nōnāgintā'}),
    (99, CARDINAL, {'ūndēcentum', 'nōnāgintā novem', 'nōnāgintā et novem', 'nōnāgintā atque novem',
                    'nōnāgintā ac novem', 'novem et nōnāgintā', 'novem atque nōnāgintā', 'novem ac nōnāgintā',
                    'novem nōnāgintā'}),
    (104, CARDINAL, {'centum quattuor', 'centum et quattuor', 'centum atque quattuor', 'centum ac quattuor',
                     'quattuor et centum', 'quattuor atque centum', 'quattuor ac centum'}),
    (1000, CARDINAL, {'mīlle'}),
    (5000, CARDINAL, {'quīnque mīlia', 'quīnque mīllia', 'quīnque mīlium', 'quīnque mīllium', 'quīnque mīlibus',
                      'quīnque mīllibus', 'quīna mīlia', 'quīna mīllia', 'quīnum mīlium', 'quīnum mīllium',
                      'quīnōrum mīlium', 'quīnōrum mīllium', 'quīnīs mīlibus', 'quīnīs mīllibus',
                      'quīnquiēns mīlle', 'quīnquiēs mīlle'}),
    (2, ORDINAL, {'secundus', 'secunda', 'secundum', 'secundī', 'secundae', 'secundō', 'secundam', 'secundā',
                  'secundōrum', 'secundārum', 'secundīs', 'secundōs', 'secundās',
                  'alter', 'altera', 'alterum', 'alterīus', 'alterī', 'alteram', 'alterō', 'alterā',
                  'alterae', 'alterōrum', 'alterārum', 'alterīs', 'alterōs', 'alterās'}),
    (1, DISTRIBUTIVE, {'singulī', 'singulae', 'singula', 'singulōrum', 'singulārum', 'singulīs', 'singulōs',
                       'singulās'}),
    (2, DISTRIBUTIVE, {'bīnī', 'bīnae', 'bīna', 'bīnōrum', 'bīnum', 'bīnārum', 'bīnīs', 'bīnōs', 'bīnās'}),
    (1000, DISTRIBUTIVE, {'mīllēnī', 'mīllēnae', 'mīllēna', 'mīllēnōrum', 'mīllēnum', 'mīllēnārum', 'mīllēnīs',
                          'mīllēnōs', 'mīllēnās', 'singula mīlia', 'singula mīllia', 'singulōrum mīlium',
                          'singulōrum mīllium', 'singulīs mīlibus', 'singulīs mīllibus'}),
    (1, ADVERB, {'semel'}),
    (5, ADVERB, {'quīnquiēns', 'quīnquiēs'}),
    (11, ADVERB, {'ūndeciēns', 'ūndeciēs'}),
    (13, ADVERB, {'terdeciēns', 'terdeciēs', 'ter deciēns', 'ter deciēs', 'tredeciēns', 'tredeciēs',
                  'deciēns ter', 'deciēs ter', 'deciēns et ter', 'deciēs et ter', 'deciēns atque ter',
                  'deciēs atque ter', 'deciēns ac ter', 'deciēs ac ter'}),
    (40, ADVERB, {'quadrāgiēns', 'quadrāgiēs', 'bis vīciēns', 'bis vīciēs'}),
    (21, ADVERB, {'semel et vīciēns', 'semel et vīciēs', 'semel atque vīciēns', 'semel atque vīciēs',
                  'semel ac vīciēns', 'semel ac vīciēs', 'vīciēns et semel', 'vīciēs et semel', 'vīciēns atque semel',
                  'vīciēs atque semel', 'vīciēns ac semel', 'vīciēs ac semel', 'vīciēns semel', 'vīciēs semel'}),
    (101, ADVERB, {'centiēns semel', 'centiēs semel'}
     | {f'{a_hundred_times} {conjunction} semel' for a_hundred_times in ('centiēns', 'centiēs')
        for conjunction in ('et', 'atque', 'ac')}
     | {f'semel {conjunction} {a_hundred_times}' for a_hundred_times in ('centiēns', 'centiēs')
        for conjunction in ('et', 'atque', 'ac')}),
    (2000, ADVERB, {'bis mīliēns', 'bis mīliēs', 'bis mīlliēns', 'bis mīlliēs'}),
    (1_000_000, ADVERB, {first + ' ' + second + ' ' + third
                         for first in ('deciēns', 'deciēs') for second in ('centiēns', 'centiēs')
                         for third in ('mīliēns', 'mīliēs', 'mīlliēns', 'mīlliēs')}
     | {first + ' ' + second for first in ('mīliēns', 'mīliēs', 'mīlliēns', 'mīlliēs')
        for second in ('mīliēns', 'mīliēs', 'mīlliēns', 'mīlliēs')}),
])
def test_every_form_of_a_number_s_words_of_one_kind(value, kind, forms):
    assert forms_of(value, kind) == forms


@pytest.mark.parametrize('value, kind, form', [
    (5, CARDINAL, 'quīnque'), (6, CARDINAL, 'sex'), (7, CARDINAL, 'septem'), (8, CARDINAL, 'octō'),
    (9, CARDINAL, 'novem'), (10, CARDINAL, 'decem'), (11, CARDINAL, 'ūndecim'), (12, CARDINAL, 'duodecim'),
    (13, CARDINAL, 'tredecim'), (13, CARDINAL, 'decem et trēs'), (13, CARDINAL, 'decem trēs'),
    (14, CARDINAL, 'quattuordecim'), (15, CARDINAL, 'quīndecim'), (17, CARDINAL, 'septendecim'),
    (20, CARDINAL, 'vīgintī'), (21, CARDINAL, 'vīgintī ūnus'), (21, CARDINAL, 'ūnus et vīgintī'),
    (21, CARDINAL, 'ūnus vīgintī'), (21, CARDINAL, 'ūnus atque vīgintī'), (22, CARDINAL, 'duo et vīgintī'),
    (30, CARDINAL, 'trīgintā'),
    (36, CARDINAL, 'sex et trīgintā'), (39, CARDINAL, 'ūndēquadrāgintā'), (39, CARDINAL, 'trīgintā novem'),
    (40, CARDINAL, 'quadrāgintā'), (50, CARDINAL, 'quīnquāgintā'), (60, CARDINAL, 'sexāgintā'),
    (70, CARDINAL, 'septuāgintā'), (73, CARDINAL, 'septuāgintā et trēs'), (80, CARDINAL, 'octōgintā'),
    (90, CARDINAL, 'nōnāgintā'), (100, CARDINAL, 'centum'), (101, CARDINAL, 'centum ūnus'),
    (101, CARDINAL, 'centum et ūnus'), (107, CARDINAL, 'centum et septem'), (115, CARDINAL, 'centum et quīndecim'),
    (120, CARDINAL, 'centum et vīgintī'), (121, CARDINAL, 'centum vīgintī ūnus'),
    (127, CARDINAL, 'centum vīgintī septem'), (200, CARDINAL, 'ducentī'), (200, CARDINAL, 'ducentae'),
    (200, CARDINAL, 'ducenta'), (200, CARDINAL, 'ducentum'), (204, CARDINAL, 'ducentī et quattuor'),
    (300, CARDINAL, 'trecentī'), (400, CARDINAL, 'quadringentī'), (500, CARDINAL, 'quīngentī'),
    (600, CARDINAL, 'sescentī'), (600, CARDINAL, 'sexcentī'), (700, CARDINAL, 'septingentī'),
    (800, CARDINAL, 'octingentī'),
    (900, CARDINAL, 'nōngentī'), (1001, CARDINAL, 'mīlle et ūnus'), (1101, CARDINAL, 'mīlle centum ūnus'),
    (1120, CARDINAL, 'mīlle centum vīgintī'), (1121, CARDINAL, 'mīlle centum vīgintī ūnus'),
    (1200, CARDINAL, 'mīlle ducentī'), (1231, CARDINAL, 'mīlle ducentī trīgintā ūnus'),
    (1764, CARDINAL, 'mīlle septingentī sexāgintā quattuor'),
    (1764, CARDINAL, 'mīlle et septingentī sexāgintā quattuor'), (2000, CARDINAL, 'duo mīlia'),
    (2000, CARDINAL, 'bīna mīlia'), (2000, CARDINAL, 'bis mīlle'),
    (2222, CARDINAL, 'duo mīlia ducentī vīgintī duo'), (2500, CARDINAL, 'duo mīlia quīngentī'),
    (3000, CARDINAL, 'tribus mīlibus'), (5000, CARDINAL, 'quīna mīlia'), (10_000, CARDINAL, 'decem mīlia'),
    (10_000, CARDINAL, 'dēna mīlia'), (21_000, CARDINAL, 'ūnum et vīgintī mīlia'),
    (100_000, CARDINAL, 'centum mīlia'), (100_000, CARDINAL, 'centēna mīlia'),
    (1_000_000, CARDINAL, 'deciēs centēna mīlia'), (1_000_000, CARDINAL, 'deciēs centum mīlia'),
    (1_000_000, CARDINAL, 'deciēs'), (1_300_000, CARDINAL, 'terdeciēns centēna mīlia'),
    (3_300_000, CARDINAL, 'ter et trīciēns centēna mīlia'), (3_300_000, CARDINAL, 'ter et trīciēns'),
    (2_700_000_000, CARDINAL, 'vīciēs ac septiēs mīliēs centēna mīlia'),
    (1, ORDINAL, 'prīmus'), (3, ORDINAL, 'tertius'), (4, ORDINAL, 'quārtus'), (5, ORDINAL, 'quīntus'),
    (6, ORDINAL, 'sextus'), (7, ORDINAL, 'septimus'), (8, ORDINAL, 'octāvus'), (9, ORDINAL, 'nōnus'),
    (10, ORDINAL, 'decimus'), (11, ORDINAL, 'ūndecimus'), (12, ORDINAL, 'duodecimus'),
    (13, ORDINAL, 'tertius decimus'), (13, ORDINAL, 'decimus tertius'), (13, ORDINAL, 'decimus et tertius'),
    (13, ORDINAL, 'tertiam decimam'), (14, ORDINAL, 'quārtus decimus'), (17, ORDINAL, 'septimus decimus'),
    (18, ORDINAL, 'duodēvīcēnsimus'), (18, ORDINAL, 'duodēvīcēsimus'), (18, ORDINAL, 'octāvus decimus'),
    (19, ORDINAL, 'ūndēvīcēnsimus'), (19, ORDINAL, 'nōnus decimus'), (20, ORDINAL, 'vīcēnsimus'),
    (20, ORDINAL, 'vīcēsimus'), (20, ORDINAL, 'vīgēnsimus'), (21, ORDINAL, 'vīcēnsimus prīmus'),
    (21, ORDINAL, 'ūnus et vīcēnsimus'), (21, ORDINAL, 'ūnus vīcēnsimus'), (21, ORDINAL, 'ūnō et vīcēsimō'),
    (22, ORDINAL, 'vīcēsimus secundus'), (22, ORDINAL, 'alter et vīcēsimus'), (28, ORDINAL, 'duodētrīcēsimus'),
    (30, ORDINAL, 'trīcēnsimus'), (40, ORDINAL, 'quadrāgēnsimus'), (50, ORDINAL, 'quīnquāgēnsimus'),
    (60, ORDINAL, 'sexāgēnsimus'), (70, ORDINAL, 'septuāgēnsimus'), (80, ORDINAL, 'octōgēnsimus'),
    (90, ORDINAL, 'nōnāgēnsimus'), (100, ORDINAL, 'centēnsimus'), (101, ORDINAL, 'centēsimus prīmus'),
    (101, ORDINAL, 'centēsimus et prīmus'), (200, ORDINAL, 'ducentēnsimus'), (300, ORDINAL, 'trecentēnsimus'),
    (400, ORDINAL, 'quadringentēnsimus'), (500, ORDINAL, 'quīngentēnsimus'), (600, ORDINAL, 'sescentēnsimus'),
    (600, ORDINAL, 'sexcentēsimus'), (700, ORDINAL, 'septingentēnsimus'), (800, ORDINAL, 'octingentēnsimus'),
    (900, ORDINAL, 'nōngentēnsimus'), (1000, ORDINAL, 'mīllēnsimus'), (1001, ORDINAL, 'mīllēsimus prīmus'),
    (1101, ORDINAL, 'mīllēsimus centēsimus prīmus'), (1121, ORDINAL, 'mīllēsimus centēsimus vīcēsimus prīmus'),
    (2000, ORDINAL, 'bis mīllēsimus'), (2222, ORDINAL, 'bis mīllēsimus ducentēsimus vīcēsimus secundus'),
    (5000, ORDINAL, 'quīnquiēns mīllēnsimus'), (10_000, ORDINAL, 'deciēns mīllēnsimus'),
    (21_000, ORDINAL, 'semel et vīciēs mīllēsimus'), (100_000, ORDINAL, 'centiēns mīllēnsimus'),
    (1_000_000, ORDINAL, 'deciēs centiēs mīllēsimus'),
    (3, DISTRIBUTIVE, 'ternī'), (3, DISTRIBUTIVE, 'trīnī'), (4, DISTRIBUTIVE, 'quaternī'), (5, DISTRIBUTIVE, 'quīnī'),
    (6, DISTRIBUTIVE, 'sēnī'), (7, DISTRIBUTIVE, 'septēnī'), (8, DISTRIBUTIVE, 'octōnī'), (9, DISTRIBUTIVE, 'novēnī'),
    (10, DISTRIBUTIVE, 'dēnī'), (10, DISTRIBUTIVE, 'dēnum'), (11, DISTRIBUTIVE, 'ūndēnī'),
    (12, DISTRIBUTIVE, 'duodēnī'), (13, DISTRIBUTIVE, 'ternī dēnī'), (14, DISTRIBUTIVE, 'quaternī dēnī'),
    (18, DISTRIBUTIVE, 'octōnī dēnī'), (18, DISTRIBUTIVE, 'duodēvīcēnī'), (19, DISTRIBUTIVE, 'novēnī dēnī'),
    (19, DISTRIBUTIVE, 'ūndēvīcēnī'), (20, DISTRIBUTIVE, 'vīcēnī'), (21, DISTRIBUTIVE, 'vīcēnī singulī'),
    (21, DISTRIBUTIVE, 'singulī et vīcēnī'), (22, DISTRIBUTIVE, 'bīnī et vīcēnī'), (30, DISTRIBUTIVE, 'trīcēnī'),
    (40, DISTRIBUTIVE, 'quadrāgēnī'), (50, DISTRIBUTIVE, 'quīnquāgēnī'), (60, DISTRIBUTIVE, 'sexāgēnī'),
    (70, DISTRIBUTIVE, 'septuāgēnī'), (80, DISTRIBUTIVE, 'octōgēnī'), (90, DISTRIBUTIVE, 'nōnāgēnī'),
    (100, DISTRIBUTIVE, 'centēnī'), (100, DISTRIBUTIVE, 'centēnum'), (101, DISTRIBUTIVE, 'centēnī singulī'),
    (101, DISTRIBUTIVE, 'centēnī et singulī'), (200, DISTRIBUTIVE, 'ducēnī'), (300, DISTRIBUTIVE, 'trecēnī'),
    (400, DISTRIBUTIVE, 'quadringēnī'), (500, DISTRIBUTIVE, 'quīngēnī'), (600, DISTRIBUTIVE, 'sescēnī'),
    (600, DISTRIBUTIVE, 'sexcēnī'), (700, DISTRIBUTIVE, 'septingēnī'), (800, DISTRIBUTIVE, 'octingēnī'),
    (900, DISTRIBUTIVE, 'nōngēnī'),
    (2000, DISTRIBUTIVE, 'bīna mīlia'), (3000, DISTRIBUTIVE, 'trīna mīlia'), (10_000, DISTRIBUTIVE, 'dēna mīlia'),
    (100_000, DISTRIBUTIVE, 'centēna mīlia'), (1_000_000, DISTRIBUTIVE, 'deciēs centēna mīlia'),
    (2, ADVERB, 'bis'), (3, ADVERB, 'ter'), (4, ADVERB, 'quater'), (6, ADVERB, 'sexiēns'), (7, ADVERB, 'septiēns'),
    (8, ADVERB, 'octiēns'), (9, ADVERB, 'noviēns'), (10, ADVERB, 'deciēns'), (12, ADVERB, 'duodeciēns'),
    (14, ADVERB, 'quaterdeciēns'), (14, ADVERB, 'quater deciēs'), (14, ADVERB, 'quattuordeciēs'),
    (15, ADVERB, 'quīndeciēns'), (15, ADVERB, 'quīnquiēs deciēs'), (16, ADVERB, 'sēdeciēns'),
    (16, ADVERB, 'sexiēs deciēs'), (17, ADVERB, 'septiēsdeciēns'), (17, ADVERB, 'septiēs deciēs'),
    (18, ADVERB, 'duodēvīciēns'), (18, ADVERB, 'octiēs deciēs'), (19, ADVERB, 'ūndēvīciēns'),
    (19, ADVERB, 'noviēs deciēs'),
    (20, ADVERB, 'vīciēns'), (22, ADVERB, 'bis et vīciēs'), (22, ADVERB, 'vīciēs et bis'), (22, ADVERB, 'vīciēs bis'),
    (30, ADVERB, 'trīciēns'), (40, ADVERB, 'quadrāgiēns'), (50, ADVERB, 'quīnquāgiēns'), (60, ADVERB, 'sexāgiēns'),
    (70, ADVERB, 'septuāgiēns'), (80, ADVERB, 'octōgiēns'), (90, ADVERB, 'nōnāgiēns'), (100, ADVERB, 'centiēns'),
    (200, ADVERB, 'ducentiēns'), (300, ADVERB, 'trecentiēns'), (600, ADVERB, 'sescentiēs'),
    (600, ADVERB, 'sexcentiēs'), (1000, ADVERB, 'mīliēns'),
    (10_000, ADVERB, 'deciēns mīliēns'), (27_000, ADVERB, 'vīciēs ac septiēs mīliēs'),
    (100_000, ADVERB, 'centiēs mīliēs'), (1_000_000, ADVERB, 'deciēs centiēs mīlliēs'),
    (1_000_000, ADVERB, 'mīlliēs mīlliēs'),
])
def test_a_form_that_a_grammar_prints(value, kind, form):
    assert form in forms_of(value, kind)


@pytest.mark.parametrize('words, value', [
    pytest.param('tertiam decimam', 13, id='the ordinal of legionem XIII'),
    pytest.param('octāvae', 8, id='the ordinal of legionis VIII'),
    pytest.param('decimā', 10, id='the ordinal of hora x'),
    pytest.param('sex', 6, id='the cardinal of milia circiter vi'),
    pytest.param('quīnquāgēna', 50, id='the distributive of singulis L sestertia'),
    pytest.param('terdeciēns centēna mīlia', 1_300_000, id='the words of a box around XIII'),
    pytest.param('septiēs centēna mīlia', 700_000, id='the words of a box around VII'),
    pytest.param('septiēs', 700_000, id='the adverb of a box around VII, without its hundred thousand'),
    pytest.param('septingenta mīlia', 700_000, id='the cardinal of a box around VII'),
    pytest.param('ter deciēs', 13, id='an adverb right before ten times, which adds to it'),
    pytest.param('centiēns et vīciēns', 12_000_000, id='the sum in phi0474.phi005.perseus-lat2.xml:1711'),
    pytest.param('trecentiēs et deciēs quīnquiēs centēna mīlia', 31_500_000,
                 id='the paces in phi1056.phi001.perseus-lat2.xml:217'),
    pytest.param('bis vīciēs', 40, id='twice right before twenty times'),
    pytest.param('bis vīciēs mīllēsimus', 40_000, id='the forty thousandth by twice twenty times'),
    pytest.param('bis vīciēs centēna mīlia', 4_000_000, id='forty hundred thousands by twice twenty times'),
    pytest.param('bis mīliēs mīliēs', 2_000_000, id='an adverb of thousands of thousands'),
    pytest.param('duodeciēs', 1_200_000, id='the adverb of overlined thousands, without its hundred thousand'),
    pytest.param('tria mīlia', 3_000, id='the words of ciↄ ciↄ ciↄ'),
    pytest.param('centum', 100, id='the cardinal that starts centumvirālī'),
    pytest.param('trium', 3, id='the cardinal that starts triumvirī'),
    pytest.param('duum', 2, id='the cardinal that starts duumvirīs'),
    pytest.param(unicodedata.normalize('NFD', 'vīgintī'), 20, id='macrons typed as combining marks'),
])
def test_a_form_of_a_number_s_words(words, value):
    assert is_a_form_of(words, value)


@pytest.mark.parametrize('words, value', [
    pytest.param('tertiam decimam', 14, id='the ordinal of another number'),
    pytest.param('tertiam decimus', 13, id='two words in two cases'),
    pytest.param('tertia decimum', 13, id='two words in two genders'),
    pytest.param('tertiam decimās', 13, id='two words in two numbers'),
    pytest.param('duōs mīlia', 2_000, id='a masculine before the thousands'),
    pytest.param('duo mīlibus', 2_000, id='the thousands in another case than their count'),
    pytest.param('viginti', 20, id='no macron'),
    pytest.param('vīgintīī', 20, id='a letter more'),
    pytest.param('vigintī', 20, id='a macron missing'),
    pytest.param('quīnque', 5_000, id='the thousands left out'),
    pytest.param('Vīgintī', 20, id='a capital'),
    pytest.param('vīgintī  ūnus', 21, id='two spaces between two words'),
    pytest.param('vīgintī ūnus ', 21, id='a space after the last word'),
    pytest.param('', 1, id='no word'),
    pytest.param('vīgintī ūnī ūnus', 21, id='a word more'),
    pytest.param('ūnus et vīgintī et', 21, id='et after the last word'),
    pytest.param('centum ūnus et vīgintī', 121, id='a unit before its ten after a higher part'),
    pytest.param('centum vīgintī et ūnus', 121, id='et after the second part of three'),
    pytest.param('bis vīciēs', 22, id='twice right before twenty times, which is forty times'),
    pytest.param('semel vīciēns', 21, id='once right before twenty times, for twenty-one times'),
    pytest.param('semel vīciēns', 20, id='once right before twenty times, for twenty times'),
    pytest.param('ter deciēs', 30, id='thrice right before ten times, which is thirteen times'),
    pytest.param('bis vīciēs semel', 41, id='twice twenty times with a rest'),
    pytest.param('bis vīciēs mīllēsimus', 22_000, id='the forty thousandth'),
    pytest.param('bis vīciēs centēna mīlia', 2_200_000, id='forty hundred thousands'),
    pytest.param('vīgintī ac ūnus', 21, id='ac before a vowel'),
    pytest.param('ūnus que vīgintī', 21, id='a conjunction outside the three'),
    pytest.param('semel centēna mīlia', 100_000, id='one hundred thousand counted by an adverb'),
    pytest.param('septiēs centēna mīlia octōgintā octō mīlia', 788_000,
                 id='hundred thousands by an adverb, and a rest'),
    pytest.param('duodēcentum', 98, id='two taken from a hundred'),
    pytest.param('singulum', 1, id='a short genitive of singulī'),
    pytest.param('quīngentī et duo mīlia', 2_500, id='the hundreds before the thousands'),
    pytest.param('septendeciēs', 17, id='an adverb with the first part of septendecim'),
    pytest.param('sexdeciēs', 16, id='an adverb with the first part of sexdecim'),
    pytest.param('duodecimus et prīmus', 13, id='the ordinals of twelve and one'),
    pytest.param('mīlle mīlia', 1_000_000, id='a thousand thousands'),
    pytest.param('semis', 1, id='a half'),
])
def test_no_form_of_a_number_s_words(words, value):
    assert not is_a_form_of(words, value)


def test_one_run_of_words_can_be_a_form_of_two_numbers():
    assert is_a_form_of('deciēs', 10) and is_a_form_of('deciēs', 1_000_000)


@pytest.mark.parametrize('kind', list(Kind))
def test_every_form_is_in_small_letters_composed_with_their_macrons_and_single_spaces(kind):
    assert [form for number in (1, 13, 21, 99, 121, 600, 1000, 2000, 1_300_000) for form in forms_of(number, kind)
            if form != ' '.join(unicodedata.normalize('NFC', form).lower().split())] == []


@pytest.mark.parametrize('value, kind', [
    pytest.param(0, CARDINAL, id='nothing'),
    pytest.param(-1, ORDINAL, id='less than nothing'),
    pytest.param(1_001, ADVERB, id='an adverb of a thousand with a rest'),
    pytest.param(1_000_001, CARDINAL, id='a rest after a million'),
    pytest.param(1_050_000, DISTRIBUTIVE, id='half a hundred thousand after a million'),
    pytest.param(1_000_000 * 100_001, ORDINAL, id='hundred thousands counted by an adverb with a rest'),
])
def test_a_number_past_the_reach_of_the_rules_of_one_kind_has_no_words_of_that_kind(value, kind):
    with pytest.raises(ValueError):
        forms_of(value, kind)


def test_a_number_past_the_reach_of_one_kind_s_rules_is_checked_against_the_other_kinds():
    assert is_a_form_of('mīlle et ūnus', 1_001)


@pytest.mark.parametrize('value', [0, 1_000_001, 1_050_000])
def test_a_number_past_the_reach_of_every_kind_s_rules_stops_its_check(value):
    with pytest.raises(ValueError):
        is_a_form_of('deciēs centēna mīlia', value)
