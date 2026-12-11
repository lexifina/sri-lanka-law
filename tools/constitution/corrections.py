"""Corrections to constitution/constitution/ (English text) found after the first build.

Run from the repository root with standard-library Python 3.10 or later:

    python tools/constitution/corrections.py      # apply them (idempotent: a corrected tree is left as it is)

1. Article 103 (Chapter XIVA, Election Commission) and Article 104: the page layout of the official consolidation
   (the marginal note "Meetings of the Commission" beside Article 104(1)) put Article 103 and Article 104(2)-(3)
   into art-104.md under the old "Repealed" heading and dropped Article 104(1). art-103.md gets Article 103;
   art-104.md gets Article 104, with (1) as printed: "The quorum for any meeting of the Commission shall be three
   members."
2. Article 117 was repealed by the Seventeenth Amendment (s. 17); as for Articles 112 to 115, no file is kept, and
   art-117.md (which held stray words of the page) is removed. art-116.md keeps the official entry "Renumbered as
   Article 111C".
"""
from pathlib import Path
D = Path(__file__).resolve().parents[2] / 'constitution' / 'constitution'
f104 = D / 'art-104.md'
lines = f104.read_text(encoding='utf-8').splitlines()
if lines[1].startswith('Repealed 103. (1) '):
    i = next(k for k, l in enumerate(lines) if l.startswith('(2) (a) The Chairman of the Commission'))
    a103 = ['# Article 103', lines[1][len('Repealed 103. '):]] + lines[2:i]
    a104 = ['# Article 104', '(1) The quorum for any meeting of the Commission shall be three members.'] + lines[i:]
    (D / 'art-103.md').write_text('\n'.join(a103) + '\n', encoding='utf-8', newline='\n')
    f104.write_text('\n'.join(a104) + '\n', encoding='utf-8', newline='\n')
(D / 'art-117.md').unlink(missing_ok=True)
print('ok')
