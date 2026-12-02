# Letter-spaced QR caption «SPSPLAST.COM» (uppercase, under the QR on model pages of the products catalog) -> «SPSPLAST.UZ».
# The 2026-12-02 pass matched only lowercase 'spsplast.com'. Glyph-level, same font (Chromium Type3 + donor.pdf).
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import pikepdf, ptxt, glyphs
SRC, DST, DONOR = sys.argv[1:4]
pdf = pikepdf.open(SRC); donor = pikepdf.open(DONOR)
lib = glyphs.Lib(pdf, [glyphs.Lib(donor)])
n = 0
for pn, pg in enumerate(pdf.pages, 1):
    for obj, res, _ in ptxt.containers(pg):
        n += glyphs.edit_container(pdf, obj, res, lib, [('SPSPLAST.COM', 'SPSPLAST.UZ')])
pdf.save(DST, object_stream_mode=pikepdf.ObjectStreamMode.generate)
print('replaced', n)
