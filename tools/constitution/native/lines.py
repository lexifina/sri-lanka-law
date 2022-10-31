"""Classify the pdfium text lines of a page by the loose glyph height of their characters (body, heading,
running header, marginal note, footnote). Usage: python lines.py <pdf> <page> [<page>...]"""
import sys, collections
import pypdfium2 as pdfium
HAL = '්'


def page_lines(pg):
    tp = pg.get_textpage(); n = tp.count_chars()
    chars = [tp.get_text_range(i, 1) for i in range(n)]
    tight = [tp.get_charbox(i) for i in range(n)]
    loose = [tp.get_charbox(i, loose=True) for i in range(n)]
    # put displaced hal / hal-kombuva glyphs back after the consonant they are drawn on
    order = []; moved = set(); dest = {}
    for i, ch in enumerate(chars):
        if ch in (HAL, 'ේ'):
            j = i - 1
            while j >= 0 and chars[j] == '‍': j -= 1
            if j >= 0 and not chars[j].strip():
                l, b, r, t = tight[i]; cx = (l + r) / 2; cy = (b + t) / 2
                c = [k for k in range(max(0, i-60), i) if 'ක' <= chars[k] <= 'ෆ'
                     and tight[k][0] - 0.3 <= cx <= tight[k][2] + 0.3 and tight[k][1] - 3 <= cy <= tight[k][3] + 6]
                if len(c) == 1:
                    moved.add(i); dest.setdefault(c[0], []).append(i)
    for i in range(n):
        if i in moved: continue
        order.append(i); order.extend(dest.get(i, []))
    lines = []; cur = []
    for i in order:
        if chars[i] in '\r\n':
            if chars[i] == '\n': lines.append(cur); cur = []
            continue
        cur.append(i)
    lines.append(cur)
    out = []
    for ln in lines:
        hs = collections.Counter(round(loose[i][3] - loose[i][1], 1) for i in ln if chars[i].strip())
        if not hs: continue
        h = hs.most_common(1)[0][0]
        y = min(tight[i][1] for i in ln if chars[i].strip()); x = min(tight[i][0] for i in ln if chars[i].strip())
        out.append((h, round(x), round(y), ''.join(chars[i] for i in ln),
                    [(chars[i], round(loose[i][3] - loose[i][1], 1), tight[i][0] if chars[i].strip() else None) for i in ln]))
    return out


if __name__ == '__main__':
    sys.path.insert(0, '.')
    from conv_si import convert
    pdf = pdfium.PdfDocument(sys.argv[1])
    for p in sys.argv[2:]:
        for h, x, y, s, _ in page_lines(pdf[int(p)-1]):
            print(p, h, x, y, convert(s)[:70])
