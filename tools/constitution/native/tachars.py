"""Per-char (font family, code, box) for the Tamil PDF via pdfium. Writes ta_chars.json: per page list of
[ch, family, l, b, r, t, loose_h]."""
import json, ctypes, re, os
import pypdfium2 as pdfium, pypdfium2.raw as R
pdf = pdfium.PdfDocument(os.environ['TA_PDF']); out = []
buf = ctypes.create_string_buffer(256); flags = ctypes.c_int()
for pg in pdf:
    tp = pg.get_textpage(); n = tp.count_chars(); rows = []
    for i in range(n):
        ch = tp.get_text_range(i, 1)
        if ch in '\r\n':
            rows.append([ch, '', 0, 0, 0, 0, 0, 1]); continue
        R.FPDFText_GetFontInfo(tp.raw, i, buf, 256, ctypes.byref(flags))
        fam = re.sub(r'^[A-Z]{6}\+', '', buf.value.decode('latin-1'))
        l, b, r, t = tp.get_charbox(i); L = tp.get_charbox(i, loose=True)
        rows.append([ch, fam, round(l, 1), round(b, 1), round(r, 1), round(t, 1), round(L[3] - L[1], 1), R.FPDFText_IsGenerated(tp.raw, i)])
    out.append(rows)
json.dump(out, open('ta_chars.json', 'w', encoding='utf-8'), ensure_ascii=False)
