"""Tamil page text from ta_chars.json: pulli glyphs drawn out of order are moved back after the consonant they
sit on, pdfium-generated spaces before marks are dropped, then each font run is converted (conv_ta)."""
import json, unicodedata
from conv_ta import convert_runs, MAPS, FAMILY
DROP_ALL_GEN = True
TRUST_STREAM = False
GAP = 4.0
CONS = set('கஙசஞடணதநபமயரலவழளறனஜஷஸஹா')


def mapped(ch, fam):
    return MAPS.get(FAMILY.get(fam, ''), {}).get(ch, ch)


def dedupe(rows):
    """Drop overprinted copies (bold effect): same code drawn again within 1pt of an earlier glyph."""
    out = []
    for i, r in enumerate(rows):
        if r[0].strip() and any(x[0] == r[0] and abs(x[2] - r[2]) < 1.0 and abs(x[3] - r[3]) < 1.0 and x[4] - x[2] > 0.5
                                for x in rows[max(0, i - 80):i]):
            continue
        out.append(r)
    return out


def split_line_ends(rows):
    """pdfium sometimes joins a line-final dash to the next line: start a new line after a glyph that is
    followed by one far to its left."""
    out = []
    for i, r in enumerate(rows):
        out.append(r)
        nx = rows[i + 1] if i + 1 < len(rows) else None
        if r[0] == '\ufffe' and nx and nx[0].strip() and nx[2] < r[2] - 50:
            out += [['\r', '', 0, 0, 0, 0, 0, 1], ['\n', '', 0, 0, 0, 0, 0, 1]]
    return out


def fix_rows(rows, stats=None):
    rows = split_line_ends(dedupe(rows))
    n = len(rows); moved = set(); dest = {}
    for i, r in enumerate(rows):
        mk = mapped(r[0], r[1])
        if mk not in ('்', 'ீ'): continue
        cx = (r[2] + r[4]) / 2 if mk == '்' else r[2] + 0.8; cy = (r[3] + r[5]) / 2
        j = i - 1
        while j >= 0 and rows[j][0] == ' ' and rows[j][7]: j -= 1
        if j >= 0 and mapped(rows[j][0], rows[j][1])[-1:] in CONS and (TRUST_STREAM or rows[j][2] - 1 <= cx <= rows[j][4] + 1):
            continue
        c = [k for k in range(max(0, i - 150), min(n, i + 150)) if k != i and mapped(rows[k][0], rows[k][1])[-1:] in CONS
             and rows[k][2] - 0.5 <= cx <= rows[k][4] + 0.5 and abs((rows[k][3] + rows[k][5]) / 2 - cy) < 6]
        if len(c) != 1 and not (j >= 0 and mapped(rows[j][0], rows[j][1])[-1:] in CONS):
            # fallback: nearest consonant on the same line, within 3pt, not already carrying this mark
            near = [(abs((rows[k][2] + rows[k][4]) / 2 - cx), k) for k in range(max(0, i - 150), min(n, i + 150))
                    if k != i and mapped(rows[k][0], rows[k][1])[-1:] in CONS and abs((rows[k][3] + rows[k][5]) / 2 - cy) < 6
                    and min(abs(rows[k][2] - cx), abs(rows[k][4] - cx)) < 3
                    and not (k + 1 < n and mapped(rows[k+1][0], rows[k+1][1]) == mk)]
            if near: c = [min(near)[1]]
        if len(c) == 1:
            moved.add(i); dest.setdefault(c[0], []).append(i)
            if stats is not None: stats['moved'] += 1
        elif stats is not None: stats['unres'] += 1
    out = []
    for i, r in enumerate(rows):
        if i in moved: continue
        out.append(r); out.extend(rows[k] for k in dest.get(i, []))
    keep = []
    for i, r in enumerate(out):
        if r[0] == ' ' and r[7] and DROP_ALL_GEN:
            pv = next((x for x in reversed(keep) if x[0].strip()), None)
            nx = next((x for x in out[i+1:] if x[0].strip()), None)
            lastr = max((x[4] for x in keep[-4:] if x[0].strip()), default=None)
            gap = nx[2] - lastr if (nx and lastr is not None) else 0
            same = pv and nx and abs(nx[3] - pv[3]) < 3
            if not (same and (gap >= 1.8 or (mapped(pv[0], pv[1]) in ').,;:' and gap > 1))): continue
            r = [' '] + r[1:]
        if r[0] == ' ' and r[7]:
            nxt = next((x for x in out[i+1:] if x[0].strip()), None)
            last = [x for x in keep[-4:] if x[0].strip()]
            if nxt and last and nxt[2] - max(x[4] for x in last) < 1.2 and abs(nxt[3] - last[-1][3]) < 3: continue
            if nxt and unicodedata.category((mapped(nxt[0], nxt[1]) or 'a')[0]) in ('Mn', 'Mc') and mapped(nxt[0], nxt[1])[0] not in '\u0bc6\u0bc7\u0bc8': continue
            if keep and mapped(keep[-1][0], keep[-1][1]) in ('ெ', 'ே', 'ை'): continue
        if r[0].strip() and keep and keep[-1][0] != ' ':
            prv = [x for x in keep[-4:] if x[0].strip()]
            if prv and r[3] <= max(x[5] for x in prv) and r[5] >= min(x[3] for x in prv) and (1.5 if {r[1], prv[-1][1]} == {'Anbu', 'Bindi(BOLD)'} else 1.2 if mapped(prv[-1][0], prv[-1][1]) in ').;:' else GAP) <= r[2] - max(x[4] for x in prv) < 40:
                keep.append([' '] + r[1:2] + [0, 0, 0, 0, 0, 1])
        keep.append(r)
    return keep


def to_text(rows):
    runs = []
    for r in rows:
        f = r[1] if r[1] in FAMILY else ''
        if runs and runs[-1][0] == f: runs[-1][1] += r[0]
        else: runs.append([f, r[0]])
    import re
    return re.sub(r'(?<=[0-9\s(])\u0bcd', '', convert_runs(runs))   # stray hidden pulli on digits


if __name__ == '__main__':
    d = json.load(open('ta_chars.json', encoding='utf-8')); st = {'moved': 0, 'unres': 0}
    pages = [to_text(fix_rows(rows, st)).replace('\r\n', '\n') for rows in d]
    json.dump(pages, open('ta_pages_u.json', 'w', encoding='utf-8'), ensure_ascii=False)
    print(st)
