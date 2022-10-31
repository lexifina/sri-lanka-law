"""Flatten the Sinhala PDF into body/heading lines in reading order (Unicode), merging the path-drawn lines.
Writes si_flat.json: [[page, kind, x, y, text], ...]; kind B (body) or H (heading)."""
import json, sys, collections, os
import pypdfium2 as pdfium
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from conv_si import convert
from lines import page_lines
BODY = {12.2, 12.3, 12.5, 12.6, 11.1, 11.4}
HEAD = {13.3, 13.6, 13.7}
fix = collections.defaultdict(list)
for p, x, y, t, glue in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'si_drawn_lines.json'), encoding='utf-8'))['lines']:
    fix[p].append((x, y, t, glue))
pdf = pdfium.PdfDocument(os.environ['SI_PDF']); out = []
for pn in range(1, len(pdf) + 1):
    rows = []
    for h, x, y, s, chs in page_lines(pdf[pn-1]):
        kind = 'B' if h in BODY or pn == 251 else 'H' if h in HEAD else None
        if not kind: continue
        rows.append([kind, x, y, chs])
    for fx, fy, ft, glue in fix.get(pn, []):
        tgt = [r for r in rows if abs(r[2] - fy) < 4.5]
        if tgt:
            r = tgt[0]; chs = r[3]
            k = len(chs) if glue == 2 else next((i for i, c in enumerate(chs) if c[2] is not None and c[2] >= fx - 1), len(chs))
            ins = [(c, -1, None) for c in (ft if glue == 1 else ' ' + ft + ' ')]
            r[3] = chs[:k] + ins + chs[k:]; r[1] = min(r[1], fx)
        else:
            rows.append(['B', fx, fy, [(c, -1, None) for c in ft]])
    rows.sort(key=lambda r: -r[2]) if pn in fix else None
    for kind, x, y, chs in rows:
        keep = [(c, h) for c, h, cx in chs if not (pn != 251 and 0 <= h < 9.5 and (c.isdigit() or c in '[]'))]
        s = ''; run = ''
        for c, h in keep:
            if h == -1: s += convert(run) + c; run = ''
            else: run += c
        s = (s + convert(run)).replace('[', '').replace(']', '')
        s = ' '.join(s.split())
        if s: out.append([pn, kind, x, y, s])
json.dump(out, open('si_flat.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
print(len(out))
