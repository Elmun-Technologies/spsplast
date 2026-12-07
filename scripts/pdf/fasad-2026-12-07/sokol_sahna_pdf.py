#!/usr/bin/env python3
"""Sokol sahnalari: devor — SPS termopanellari, yer — SPS bruschatkasi (2026-12-07, egasi: «hamma narsasi o'zimizniki bo'lsin»).
  python3 sokol_sahna_pdf.py <qolip MAX.pdf> <mahsulot MAX.pdf> <rasm papkasi: new_sl00N.png> <chiqish papkasi>
Sahna XObject (tik, ~0.696) rasm markazidan shu nisbatga kesilib, manba o'lchamida (kichraytirilmay) yoziladi.
"""
import io, os, sys
import pikepdf
from pikepdf import Name
from PIL import Image
Q, M, R, OUT = sys.argv[1:5]
PLAN = {Q: {58: 'sl002', 59: 'sl004'}, M: {90: 'sl001', 91: 'sl003', 92: 'sl002', 93: 'sl004'}}


def cover(im, ar):
    w, h = im.size
    if w / h > ar: nw = round(h * ar); return im.crop(((w - nw) // 2, 0, (w - nw) // 2 + nw, h))
    nh = round(w / ar); return im.crop((0, (h - nh) // 2, w, (h - nh) // 2 + nh))


for src, pages in PLAN.items():
    pdf = pikepdf.open(src)
    for pn, k in pages.items():
        pg = pdf.pages[pn - 1]
        sc = [o for n, o in pg.Resources.XObject.items() if o.get('/Subtype') == '/Image'
              and 1300 < int(o.Height) < 2400 and int(o.Width) < int(o.Height)][0]
        im = cover(Image.open(f'{R}/new_{k}.png').convert('RGB'), int(sc.Width) / int(sc.Height))
        b = io.BytesIO(); im.save(b, 'JPEG', quality=96, subsampling=0, optimize=True)
        sc.write(b.getvalue(), filter=Name.DCTDecode); sc.Width, sc.Height = im.size
        print(os.path.basename(src)[:24], pn, k, im.size, flush=True)
    dst = os.path.join(OUT, os.path.basename(src).replace('.pdf', '.new.pdf'))
    pdf.save(dst, object_stream_mode=pikepdf.ObjectStreamMode.generate); print('saved', dst)
