"""Convert the legacy-font Tamil text layer (Anbu / Bindi: one table; GPRasanji: Bamini layout) to Unicode.
Glyph codes map to Tamil in visual order; prefix vowel signs (e, ee, ai) are then moved after their consonant
and joined with a following aa / au length mark into the two-part vowel signs."""
import json, os, re
HERE = os.path.dirname(os.path.abspath(__file__))
MAPS = json.load(open(os.path.join(HERE, 'ta_glyphs.json'), encoding='utf-8'))
FAMILY = {'Anbu': 'anbu', 'Bindi(BOLD)': 'anbu', 'GPRasanji': 'bamini', 'GPRasanjiBold': 'bamini'}
C = '[க-ஹ]'
PRE = re.compile('([ெேை])((?:க்ஷ)|%s)(ா|ௗ)?' % C)
JOIN = {('ெ', ''): 'ெ', ('ே', ''): 'ே', ('ை', ''): 'ை',
        ('ெ', 'ா'): 'ொ', ('ே', 'ா'): 'ோ', ('ெ', 'ௗ'): 'ௌ'}


def convert_runs(runs):
    """runs: list of (family, text). Returns Unicode text."""
    out = []
    for fam, t in runs:
        m = MAPS.get(FAMILY.get(fam, ''), None)
        if m is None:
            out.append(t); continue
        i = 0
        while i < len(t):
            for L in (3, 2, 1):
                k = t[i:i+L]
                if len(k) == L and k in m:
                    out.append(m[k]); i += L; break
            else:
                out.append(t[i]); i += 1
    s = ''.join(out)
    def fix(mm):
        k = (mm.group(1), mm.group(3) or '')
        return mm.group(2) + JOIN[k] if k in JOIN else mm.group(0)
    s = s.replace('\u0bc1\u0bc2', '\u0bc2').replace('\u0bbe\u0bcd', '\u0bb0\u0bcd')
    s = s.replace('\u0bbe\u0bbf', '\u0bb0\u0bbf').replace('\u0bbe\u0bc0', '\u0bb0\u0bc0')
    return PRE.sub(fix, s)
