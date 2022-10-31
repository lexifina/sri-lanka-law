"""Split si_flat.json into preamble / article / schedule Markdown files under out/si/."""
import json, re, os, sys
d = json.load(open('si_flat.json', encoding='utf-8'))
SUF = ['', 'අ', 'ආ', 'ඇ', 'ඈ', 'ඉ', 'ඊ', 'ඊඊ', 'ඊඊඊ', 'උ', 'උඋ', 'ඌ', 'එ', 'ඒ', 'ඔ', 'ඕ', 'ක', 'ග', 'ච', 'ජ', 'ට', 'ඩ']
LAT = ['', 'a', 'b', 'c', 'd', 'e', 'f', 'ff', 'fff', 'g', 'gg', 'h', 'j', 'k', 'l', 'm', 'n', 'p', 'q', 'r', 's', 't']
ART = re.compile(r'^(\d{1,3})\s?([අ-ෆ]{0,3})\s?\.\s?(?=\S)')
LABEL = re.compile(r'^(\(\s?[\dа-яa-zA-Zඅ-ෆivxIVX]{1,6}\s?\)|\d{1,3}[අ-ෆ]{0,3}\s?\.|[ivx]{1,5}\))')
TERM = ('.', ';', ':', '—', ':-', '-')
SCHED = ['පළමු වන උපලේඛනය', 'දෙවන උපලේඛනය', 'තුන්වන උපලේඛනය', 'හතරවන උපලේඛනය', 'පස්වන උපලේඛනය',
         'හයවන උපලේඛනය', 'හත්වන උපලේඛනය', 'අටවන උපලේඛනය', 'නවවන උපලේඛනය']
docs = []          # [key, title, [paragraphs]]
CHAP = re.compile(r'^[IVXL]+\s?[අආ]?\s?වන පරිච්ඡේදය$')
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
    if p < 23: continue
    if p == 23:
        if cur is None: start('preamble', 'පූර්විකාව')
        add(x, s); continue
    if p < 248:
        if k == 'H' and p not in (68, 69): continue
        if CHAP.match(s): skipping = True; continue
        if s.startswith('* ') and p >= 245:
            start('transitional-21st-amendment', s[2:].strip()); prev = None; trans = True; skipping = False; continue
        if trans:
            if not cur[2] and not ART.match(s): cur[1] += ' ' + s; continue
            add(x, s); continue
        m = ART.match(s)
        if skipping and not m: continue
        if m and k == 'B':
            n, suf = int(m.group(1)), m.group(2)
            if suf in SUF:
                aid = (n, SUF.index(suf))
                old = [dd for dd in docs if dd[0] == 'art-%03d%s' % (n, LAT[aid[1]])]
                stub = old and len(old[0][2]) == 1 and len(old[0][2][0]) < 20
                if aid > cur_id and n <= cur_id[0] + 3 or stub:
                    for dd in old: docs.remove(dd)
                    cur_id = aid
                    skipping = False
                    start('art-%03d%s' % (n, LAT[aid[1]]), '%d%s වන ව්‍යවස්ථාව' % (n, suf))
                    prev = None; add(x, s[m.end():].strip(), True); continue
        add(x, s); continue
    # schedules
    t = s.strip()
    if t in SCHED or (p == 251 and 'තුන්වන උපලේඛනය' in t):
        i = SCHED.index('තුන්වන උපලේඛනය' if p == 251 else t)
        start('schedule-%02d' % (i + 1), t if p != 251 else 'තුන්වන උපලේඛනය'); prev = None; continue
    if cur and cur[0].startswith('schedule'): add(x, s, k == 'H')
os.makedirs(os.path.join(os.environ.get('OUT', 'out'), 'si'), exist_ok=True)
for f in os.listdir(os.path.join(os.environ.get('OUT', 'out'), 'si')): os.remove(os.path.join(os.path.join(os.environ.get('OUT', 'out'), 'si'), f))
stubs = []
for key, title, paras in docs:
    body = '\n'.join(paras).strip()
    if key.startswith('art') and re.fullmatch(r'ඉවත් කරන ලද[ීි]\.?', body):
        stubs.append(key); continue
    open(os.path.join(os.environ.get('OUT', 'out'), 'si', '%s.md' % key), 'w', encoding='utf-8', newline='\n').write('# %s\n%s\n' % (title, body))
print(len(docs), 'docs;', 'repealed stubs skipped:', stubs)
