"""Split ta_flat.json into preamble / article / schedule Markdown files under out/ta/."""
import json, re, os, sys
d = json.load(open('ta_flat.json', encoding='utf-8'))
SUF = ['', 'அ', 'ஆ', 'இ', 'ஈ', 'உ', 'ஊ', 'ஊஊ', 'ஊஊஊ', 'எ', 'எஎ', 'ஏ', 'ஒ', 'ஓ', 'ஒள', 'க', 'ங', 'ஞ', 'ட', 'ண', 'த', 'ந']
LAT = ['', 'a', 'b', 'c', 'd', 'e', 'f', 'ff', 'fff', 'g', 'gg', 'h', 'j', 'k', 'l', 'm', 'n', 'p', 'q', 'r', 's', 't']
ART = re.compile(r"^(\d{1,3})(?:\.(?=[அ-ஹ]{1,3}\.)|\.\s(?=[அ-ஹ]{1,2}\sநீக்கப்பட்ட))?\s?([அ-ஹ]{0,3})\s?(?:[.']\s?(?=\S)|[.']?\s*$|\s(?=\(1\)|\d{3}\s?[அ-ஹ]{1,3} என்னும்|நீக்கப்பட்ட))")
LABEL = re.compile(r'^(\(\s?[\da-zA-Z\u0b80-\u0bffivxIVX]{1,6}\s?\)|\d{1,3}[அ-ஹ]{0,3}\s?\.|[ivx]{1,5}\))')
TERM = ('.', ';', ':', '—', ':-', '-')
SCHED = ['முதலாம் அட்டவணை', 'இரண்டாம் அட்டவணை', 'மூன்றாம் அட்டவணை', 'நான்காம் அட்டவணை', 'ஐந்தாம் அட்டவணை',
         'ஆறாம் அட்டவணை', 'ஏழாம் அட்டவணை', 'எட்டாம் அட்டவணை', 'ஒன்பதாம் அட்டவணை']
docs = []          # [key, title, [paragraphs]]
CHAP = re.compile(r'^அத்தியாயம்\s?[IVXL]+(\s?[அஆ])?$')
skipping = False; trans = False
cur = None; cur_id = (0, 0); prev = None
def start(key, title):
    global cur
    cur = [key, title, []]; docs.append(cur)
def add(x, s, force_new=False):
    global prev
    paras = cur[2]
    newp = force_new or not paras or LABEL.match(s) or (prev and prev[1].endswith(TERM) and x > prev[0] + 4)
    if newp: paras.append(s)
    else: paras[-1] = paras[-1] + ' ' + s
    prev = (x, s)
for p, k, x, y, s in d:
    if p < 17 or p == 18: continue
    if p == 17:
        if cur is None: start('preamble', 'முகவுரை')
        add(x, s); continue
    if p < 239:
        if k == 'H' and p == 235 and s.startswith('அரசியலமைப்புக்கான இருபத்தோராவது'):
            start('transitional-21st-amendment', s); prev = None; trans = True; skipping = False; continue
        if trans and k == 'H': cur[1] += ' ' + s; continue
        if k == 'H' and p not in (60, 61) and not ART.match(s): continue
        if CHAP.match(s): skipping = True; continue
        if trans:
            add(x, s); continue
        m = ART.match(s)
        if skipping and not m: continue
        if m:
            n, suf = int(m.group(1)), m.group(2)
            if suf in SUF:
                aid = (n, SUF.index(suf))
                old = [dd for dd in docs if dd[0] == 'art-%03d%s' % (n, LAT[aid[1]])]
                stub = old and len(old[0][2]) == 1 and len(old[0][2][0]) < 20
                if aid > cur_id and n <= cur_id[0] + 3 or stub:
                    for dd in old: docs.remove(dd)
                    cur_id = aid
                    skipping = False
                    start('art-%03d%s' % (n, LAT[aid[1]]), 'உறுப்புரை %d%s' % (n, suf))
                    prev = None; add(x, s[m.end():].strip(), True); continue
        add(x, s); continue
    # schedules
    t = s.strip()
    hit = [i for i, h in enumerate(SCHED) if t.startswith(h)] if k == 'H' else []
    if hit:
        start('schedule-%02d' % (hit[0] + 1), t); prev = None; continue
    if cur and cur[0].startswith('schedule'): add(x, s, k == 'H')
os.makedirs(os.path.join(os.environ.get('OUT', 'out'), 'ta'), exist_ok=True)
for f in os.listdir(os.path.join(os.environ.get('OUT', 'out'), 'ta')): os.remove(os.path.join(os.path.join(os.environ.get('OUT', 'out'), 'ta'), f))
stubs = []
for key, title, paras in docs:
    body = '\n'.join(paras).strip()
    if key.startswith('art') and re.fullmatch(r'(ඉවත් කරන ලද[ීි]|நீக்கப்பட்டது|நீக்கப்பட்டுள்ளது)\.?', body):
        stubs.append(key); continue
    open(os.path.join(os.environ.get('OUT', 'out'), 'ta', '%s.md' % key), 'w', encoding='utf-8', newline='\n').write('# %s\n%s\n' % (title, body))
print(len(docs), 'docs;', 'repealed stubs skipped:', stubs)
