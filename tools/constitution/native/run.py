"""Rebuild the Sinhala and Tamil texts (constitution/constitution/si/ and ta/) from Parliament's PDFs.

    python tools/constitution/native/run.py [constitution-si.pdf constitution-ta.pdf]

Downloads https://www.parliament.lk/files/pdf/constitution-si.pdf and constitution-ta.pdf when no paths are
given. Needs pypdfium2 (PDF text layer with glyph boxes); everything else is the standard library.

Both PDFs carry a text layer in pre-Unicode fonts, so copied text is unreadable:
- Sinhala (IskoolaPota, embedded subsets): conjunct and consonant+vowel-sign glyphs have no Unicode value in the
  PDF's ToUnicode map, which gives their glyph id instead. si_glyphs.json maps each such glyph id to its Unicode
  sequence; conv_si.py applies it and moves the visual-order kombuva after its consonant. A few hal glyphs that
  the PDF draws after the word are put back on the consonant they sit on (lines.py). The few body lines Parliament
  drew as outlines (no text layer) are in si_drawn_lines.json, read from the page image.
- Tamil (Anbu / Bindi and GPRasanji, a Bamini layout): ta_glyphs.json maps each font code to Tamil;
  extract_ta.py puts pulli / ii / uu glyphs drawn out of order back on their consonant, drops overprinted
  (bold-effect) copies and spacing artefacts, and conv_ta.py reorders the prefix vowel signs.
Lines are classed by glyph size: body text is kept; running heads, page numbers, marginal notes, footnotes,
footnote markers and the [ ] amendment brackets are left out, as in the English files. Chapter headings are left
out; the text is split into preamble.md, art-NNN.md (same names as the English files), schedule-NN.md and
transitional-21st-amendment.md. Articles printed only as "repealed" get no file.
"""
import os, subprocess, sys, tempfile, shutil, urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
URLS = {'si': 'https://www.parliament.lk/files/pdf/constitution-si.pdf',
        'ta': 'https://www.parliament.lk/files/pdf/constitution-ta.pdf'}


def main():
    work = Path(tempfile.mkdtemp())
    pdfs = {}
    for i, lang in enumerate(('si', 'ta')):
        if len(sys.argv) > 2:
            pdfs[lang] = Path(sys.argv[1 + i]).resolve()
        else:
            pdfs[lang] = work / ('constitution-%s.pdf' % lang)
            req = urllib.request.Request(URLS[lang], headers={'User-Agent': 'Mozilla/5.0'})
            pdfs[lang].write_bytes(urllib.request.urlopen(req, timeout=300).read())
    env = dict(os.environ, SI_PDF=str(pdfs['si']), TA_PDF=str(pdfs['ta']), OUT=str(work / 'out'))
    for script in ('flat_si.py', 'build_si.py', 'tachars.py', 'flat_ta.py', 'build_ta.py'):
        subprocess.run([sys.executable, '-X', 'utf8', str(HERE / script)], cwd=work, env=env, check=True)
    for lang in ('si', 'ta'):
        dest = ROOT / 'constitution' / 'constitution' / lang
        dest.mkdir(parents=True, exist_ok=True)
        for f in dest.glob('*.md'):
            if f.name != 'README.md':
                f.unlink()
        for f in sorted((work / 'out' / lang).glob('*.md')):
            shutil.copy(f, dest / f.name)
        print(lang, len(list(dest.glob('*.md'))) - (dest / 'README.md').exists(), 'files')
    shutil.rmtree(work, ignore_errors=True)


if __name__ == '__main__':
    main()
