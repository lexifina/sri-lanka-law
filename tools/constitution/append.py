"""Write constitution/constitution/notes.json from the Parliament of Sri Lanka's consolidated Constitution PDF.

    python tools/constitution/append.py [constitution.pdf]

Reads (or downloads) https://www.parliament.lk/files/pdf/constitution.pdf, extracts text with `pdftotext -layout`
(poppler) and collects the official amendment footnotes printed at the foot of each page ("N - Substituted by the
... Amendment to the Constitution Sec. ...", "Inserted by", "Repealed by", ...). Each footnote is recorded with its
number, the page, and the Articles whose text begins or continues on that page (the provision the footnote marks is
one of them). Footnotes that repeal a provision are also listed under "status" as state "repealed".
Each recorded note is checked to occur in the extracted text (whitespace-normalised): N/N match is printed.
Commit with Kind: documentation.

    python tools/constitution/append.py native [constitution-si.pdf constitution-ta.pdf]

Rebuilds the Sinhala and Tamil texts under constitution/constitution/si/ and ta/ (see native/run.py).
"""
import json, re, subprocess, sys, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
URL = 'https://www.parliament.lk/files/pdf/constitution.pdf'
NOTE = re.compile(r'(?:^| )(\d{1,3}) - (.+?)(?= \d{1,3} - |$)')


def norm(s):
    return re.sub(r'\s+', ' ', s).strip()


def main():
    if len(sys.argv) > 1 and sys.argv[1] == 'native':
        sys.argv = sys.argv[1:]
        sys.path.insert(0, str(Path(__file__).resolve().parent / 'native'))
        import run
        return run.main()
    pdf = Path(sys.argv[1]) if len(sys.argv) > 1 else None
    if not pdf:
        pdf = ROOT / 'constitution.pdf'
        req = urllib.request.Request(URL, headers={'User-Agent': 'Mozilla/5.0'})
        pdf.write_bytes(urllib.request.urlopen(req, timeout=180).read())
    raw = subprocess.run(['pdftotext', '-layout', str(pdf), '-'], capture_output=True, check=True).stdout
    text = raw.decode('latin-1')
    pages = text.split('\f')
    notes, status, cur = [], [], None
    for pno, page in enumerate(pages, 1):
        lines = page.splitlines()
        arts = [cur] if cur else []
        body, foot = [], []
        for i, line in enumerate(lines):
            m = re.match(r'^ {0,30}(\d{1,3}[A-Z]{0,2})\. ', line)
            if re.match(r'^ {0,10}\d{1,3} - ', line):
                foot.append(norm(line))
                continue
            if foot and re.match(r'^ {4,}\S', line) and not m:
                foot[-1] += ' ' + norm(line)
                continue
            if m and len(line) - len(line.lstrip()) < 30:
                a = m.group(1)
                if a not in arts:
                    arts.append(a)
                cur = a
        for f in foot:
            for n, txt in NOTE.findall(f):
                arts_s = ', '.join(a for a in arts if a)
                notes.append({'provision': f'footnote {n} (page {pno}; Articles on the page: {arts_s})',
                              'note': f'{n} - {txt}', 'source': URL})
                if re.search(r'\brepealed by\b', txt, re.I):
                    status.append({'provision': f'footnote {n} (page {pno}; Articles on the page: {arts_s})',
                                   'state': 'repealed', 'by': re.split(r'(?i)repealed by ', txt)[1].rstrip('.'), 'what': txt,
                                   'date': '', 'source': URL})
    flat = norm(text)
    ok = sum(norm(n['note']) in flat for n in notes)
    out = {'status': status, 'notes': notes}
    (ROOT / 'constitution/constitution/notes.json').write_text(
        json.dumps(out, ensure_ascii=False, indent=2) + '\n', encoding='utf-8', newline='\n')
    print(f'{len(status)} repealed, {len(notes)} footnotes; {ok}/{len(notes)} match')


if __name__ == '__main__':
    main()
