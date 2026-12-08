#!/usr/bin/env python3
"""Karniz betlaridagi sahnani egasining asl renderiga qaytaradi (2026-12-08, egasi: «after renderlarni o'zim bergan edim,
o'shalardan qil, hovli generatsiya qilma»). Chizma va «изделие» (qolip profilidan) o'zgarmaydi — faqat sahna rasmi va
uning `cm` matritsasi karniz_pdf.py / karniz_mahsulot_pdf.py dan oldingi holatga qaytadi.

  python3 karniz_sahna_qaytar.py <joriy MAX.pdf> <karnizdan oldingi MAX.pdf> <chiqish.pdf> qolip|mahsulot
"""
import re, sys
import pikepdf
from pikepdf import Name
CUR, OLD, DST, KIND = sys.argv[1:5]
PAGES = [35, 36, 37, 38, 39] if KIND == 'qolip' else [52, 53, 54, 55, 57]


def stream(pg):
    c = pg.Contents
    return c if not isinstance(c, pikepdf.Array) else c[0]


def scene_name(pg):
    for n, o in pg.Resources.XObject.items():
        if o.get('/Subtype') == '/Image' and int(o.Width) > 2000 and int(o.Height) < 1600: return str(n)


cur, old = pikepdf.open(CUR), pikepdf.open(OLD)
for pn in PAGES:
    po, pc = old.pages[pn - 1], cur.pages[pn - 1]
    n = scene_name(po); xo_old, xo_cur = po.Resources.XObject[n], pc.Resources.XObject[n]
    assert str(xo_old.get('/Filter')) == '/DCTDecode' and '/DecodeParms' not in xo_old, n
    xo_cur.write(xo_old.read_raw_bytes(), filter=Name.DCTDecode)
    for k in ('/DecodeParms', '/SMask', '/Decode'):
        if k in xo_cur: del xo_cur[k]
    xo_cur.Width, xo_cur.Height = int(xo_old.Width), int(xo_old.Height); xo_cur.ColorSpace = pikepdf.Array([Name.ICCBased, cur.copy_foreign(xo_old.ColorSpace[1])]) if isinstance(xo_old.ColorSpace, pikepdf.Array) else Name(str(xo_old.ColorSpace)); xo_cur.BitsPerComponent = int(xo_old.BitsPerComponent)
    pat = re.compile(rb'([-\d.]+\s+[-\d.]+\s+[-\d.]+\s+[-\d.]+\s+[-\d.]+\s+[-\d.]+)\s+cm([^Q]{0,120}?)' + re.escape(n.encode()) + rb'\s+Do')
    cm_old = pat.search(stream(po).read_bytes()).group(1)
    sc = stream(pc); cs = sc.read_bytes(); m = pat.search(cs)
    sc.write(cs[:m.start(1)] + cm_old + cs[m.end(1):])
    print(pn, n, int(xo_cur.Width), 'x', int(xo_cur.Height), cm_old.decode())
cur.save(DST, object_stream_mode=pikepdf.ObjectStreamMode.generate)
print('saved', DST)
