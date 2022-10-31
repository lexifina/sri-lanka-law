"""Convert the Iskoola Pota text layer of the Sinhala Constitution PDF to Unicode.

The PDF's ToUnicode maps glyphs without a single code point (conjuncts, consonant+vowel-sign ligatures) to
their glyph id; si_map.json maps each such glyph id to its logical Unicode sequence. Pre-base vowel signs
(kombuva) come in visual order and are moved after their consonant cluster, combining with a following
aela-pilla / hal / gayanukitta into the precomposed sign.
"""
import json, re, os
HERE = os.path.dirname(os.path.abspath(__file__))
MAP = {chr(int(k, 16)): v for k, v in json.load(open(os.path.join(HERE, 'si_glyphs.json'), encoding='utf-8')).items()}
C = '[ක-ෆ]'
KOMB = re.compile('([ෙෛ])((?:%s්‍)*%s(?:්‍[රය])?)'
                  '(ා්|්|ා|ෟ|ේ|ො|ෝ)?' % (C, C))
COMBINE = {('ෙ', ''): 'ෙ', ('ෙ', '්'): 'ේ', ('ෙ', 'ා'): 'ො',
           ('ෙ', 'ා්'): 'ෝ', ('ෙ', 'ෟ'): 'ෞ', ('ෛ', ''): 'ෛ',
           ('ෙ', 'ේ'): 'ේ', ('ෙ', 'ො'): 'ො', ('ෙ', 'ෝ'): 'ෝ'}


def convert(s):
    s = ''.join(MAP.get(ch, ch) for ch in s)
    def fix(m):
        k = (m.group(1), m.group(3) or '')
        if k not in COMBINE:
            return m.group(0)
        return m.group(2) + COMBINE[k]
    return KOMB.sub(fix, s)
