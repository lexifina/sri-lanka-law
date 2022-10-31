# இலங்கைச் சனநாயக சோசலிசக் குடியரசின் அரசியலமைப்பு (Tamil text)

The Tamil text of the Constitution of the Democratic Socialist Republic of Sri Lanka, as amended up to
31 October 2022 (Twenty-first Amendment), from Parliament's consolidated edition (Revised Edition 2023).
Under Article 23 laws are enacted in Sinhala and Tamil; the English files in the parent folder are the
translation.

- Source: <https://www.parliament.lk/files/pdf/constitution-ta.pdf>, retrieved 2026-12-10,
  sha256 `4b590c2802548fcfc93aab27010210bcb7c8106b6c860c145cf77bebaa61ac2a`.
- Files: `preamble.md`, one `art-NNN.md` per Article (same names as the English files), the Schedules
  (`schedule-NN.md`) and `transitional-21st-amendment.md` (sections 30 and 31 of the Twenty-first Amendment,
  printed after Article 172 in the edition). The Third Schedule (words and music of the National Anthem) is
  printed as an image only and has no file. Articles printed only as repealed (33A, 96A, 112, 113, 113A, 114, 115,
  117) have no file.
- Left out, as in the English files: running heads, page numbers, chapter headings, marginal notes, the
  amendment footnotes, footnote markers and the [ ] brackets marking amended text.
- Text: the PDF's text layer is in pre-Unicode Tamil fonts (Anbu and Bindi, and GPRasanji in a Bamini layout);
  `tools/constitution/native/` maps each font code to Unicode, puts the pulli and vowel-sign glyphs the PDF
  draws out of order back on their consonant and restores the logical order of the prefix vowel signs.
- Checked against an OCR reading of 15 pages (86.8% of words agree); every disagreeing line on pages 17, 23,
  37, 140 and 250 was checked by eye against the page image, and in each case the converted text matched the
  page (the disagreements are OCR errors and the order of marginal notes).

Rebuild: `python tools/constitution/append.py native`.
