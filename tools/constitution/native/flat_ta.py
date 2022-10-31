"""Flatten the Tamil PDF into body/heading lines (Unicode). Writes ta_flat.json: [[page, kind, x, y, text], ...]."""
import json, collections, re
from extract_ta import fix_rows, to_text, mapped
BODY = {10.8, 10.1, 11.1}
HEAD = {10.9, 10.3, 11.8, 12.0, 12.1, 12.4}
d = json.load(open('ta_chars.json', encoding='utf-8')); out = []; sup = collections.Counter()
for pn in range(1, len(d) + 1):
    rows = fix_rows(d[pn-1]); lines = []; cur = []
    for r in rows:
        if r[0] == '\n': lines.append(cur); cur = []
        elif r[0] != '\r': cur.append(r)
    lines.append(cur)
    for ln in lines:
        hs = collections.Counter(r[6] for r in ln if r[0].strip())
        if not hs: continue
        h = hs.most_common(1)[0][0]
        kind = 'B' if h in BODY else 'H' if h in HEAD else None
        if not kind and h in (8.9, 9.1, 9.7) and re.fullmatch(r'\d{1,3}[\u0b85-\u0bb9]{0,3}\.', to_text(ln).strip()):
            kind = 'B'
        if not kind: continue
        keep = []
        bs = sorted(r[3] for r in ln if r[0].strip()); base = bs[len(bs) // 2]
        brk = set()
        for qi, q in enumerate(ln):
            if q[0] == '[':
                k = qi - 1
                while k >= 0 and mapped(ln[k][0], ln[k][1]).isdigit() and ln[k][3] > base + 1.0:
                    brk.add(k); k -= 1
        for qi, r in enumerate(ln):
            if qi in brk: sup[r[0]] += 1; continue
            if r[0].strip() and ((r[6] < h - 0.8 and r[3] > base + 0.8) or r[6] < h - 1.2 or r[3] > base + 2.5) and (mapped(r[0], r[1]).isdigit() or r[0] in '[]'):
                sup[r[0]] += 1; continue          # superscript footnote marker
            keep.append(r)
        s = to_text(keep).replace('[', '').replace(']', '')
        s = ' '.join(s.split())
        x = min(r[2] for r in ln if r[0].strip()); y = min(r[3] for r in ln if r[0].strip())
        if s: out.append([pn, kind, round(x), round(y), s])
# a footnote marker set as its own line, raised just above the text it marks
out = [e for i, e in enumerate(out) if not (re.fullmatch(r'\d{1,3}', e[4]) and i + 1 < len(out) and out[i+1][0] == e[0]
       and 2 <= e[3] - out[i+1][3] <= 12 and 0 < out[i+1][2] - e[2] <= 15)]
json.dump(out, open('ta_flat.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
print(len(out), sum(sup.values()))
