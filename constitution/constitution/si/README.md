# ශ්‍රී ලංකා ප්‍රජාතාන්ත්‍රික සමාජවාදී ජනරජයේ ආණ්ඩුක්‍රම ව්‍යවස්ථාව (Sinhala text)

The Sinhala text of the Constitution of the Democratic Socialist Republic of Sri Lanka, as amended up to
31 October 2022 (Twenty-first Amendment), from Parliament's consolidated edition (Revised Edition 2023).
Under Article 23 laws are enacted in Sinhala and Tamil; the English files in the parent folder are the
translation.

- Source: <https://www.parliament.lk/files/pdf/constitution-si.pdf>, retrieved 2026-12-10,
  sha256 `286f8fde0b00ca4854b1e904baa0fbcd59da7b9b93b9ceced2650bffbaa30bc8`.
- Files: `preamble.md`, one `art-NNN.md` per Article (same names as the English files), `schedule-01.md` to
  `schedule-09.md`, and `transitional-21st-amendment.md` (sections 30 and 31 of the Twenty-first Amendment,
  printed after Article 172 in the edition). Articles printed only as repealed (33A, 96A, 112, 113, 113A, 114,
  115, 117) have no file.
- Left out, as in the English files: running heads, page numbers, chapter headings, marginal notes, the
  amendment footnotes (recorded in `../notes.json`), footnote markers and the [ ] brackets marking amended text.
- Text: the PDF's text layer uses glyph ids for conjuncts and consonant+vowel-sign glyphs and draws the kombuva
  before its consonant; `tools/constitution/native/` maps each glyph id to Unicode and restores the logical
  order. 27 body lines that the PDF draws as outlines, and the word ස්වස්ති (an image), were read from the page
  image (`si_drawn_lines.json`).
- Checked against an OCR reading of 23 pages (82.6% of words agree); every disagreeing line on pages 30, 31,
  110, 210 and 262 was checked by eye against the page image, and in each case the converted text matched the
  page (the disagreements are OCR errors).

Rebuild: `python tools/constitution/append.py native`.
