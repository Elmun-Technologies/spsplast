#!/usr/bin/env python3
"""Egasining 2-tekshiruvi (2026-12-09): yangi qolip kvadratlari (<dir>/sq<bet>.png) + KPL-001 sahnasi.
    python3 patch_2tekshiruv.py <kirish.pdf> <chiqish.pdf> <dir>
KPL-001 (52-bet): sahna = nalichnik sahnasi (47-bet rasmi, etagidagi baza — aynan shu mahsulot), strelka bazaga."""
import sys, io, glob, os, re, pikepdf
from pikepdf import Name, PdfImage
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from strelka import arrow_ops
SRC, DST, DIR = sys.argv[1:4]
SQ = (206, 516)
def jpeg(im, q=97):
    b = io.BytesIO(); im.convert('RGB').save(b, 'JPEG', quality=q, subsampling=0, optimize=True); return b.getvalue()
def imgs(pg): return {(int(v.Width), int(v.Height)): v for k, v in pg.Resources.XObject.items() if v.get('/Subtype') == '/Image'}
pdf = pikepdf.open(SRC)
for f in sorted(glob.glob(f'{DIR}/sq*.png')):
    pn = int(os.path.basename(f)[2:-4]); xo = imgs(pdf.pages[pn - 1])[(2520, 3552)]
    L = PdfImage(xo).as_pil_image().convert('RGB'); L.paste(Image.open(f).convert('RGB'), SQ)
    xo.write(jpeg(L), filter=Name.DCTDecode); print(pn, end=' ', flush=True)
# --- KPL-001 sahnasi ---
KPL001_TIP = (0.425, 0.787, 188)      # rasm ulushida (x, y), ANG
src = [v for k, v in imgs(pdf.pages[46]).items() if k not in {(2520, 3552), (744, 744), (900, 900), (1400, 1400)}][0]
pg = pdf.pages[51]
name, dst = [(str(n), o) for n, o in pg.Resources.XObject.items() if o.get('/Subtype') == '/Image' and (int(o.Width), int(o.Height)) not in {(2520, 3552), (744, 744), (900, 900), (1400, 1400)}][0]
dst.write(src.read_raw_bytes(), filter=Name.DCTDecode); dst.Width, dst.Height = src.Width, src.Height
st = pg.Contents if not isinstance(pg.Contents, pikepdf.Array) else pg.Contents[0]
cs = st.read_bytes()
cs = re.sub(rb'% sps-strelka\n.*? f Q\n', b'', cs, flags=re.S); assert b'sps-strelka' not in cs
m = re.search(rb'([-\d.]+) 0 0 ([-\d.]+) ([-\d.]+) ([-\d.]+) cm[^Q]*?' + re.escape(name.encode()) + rb' Do\s*Q\s*', cs)
a, d, e, f = map(float, m.groups()); x, y, ang = KPL001_TIP
st.write(cs[:m.end()] + b'% sps-strelka\n' + arrow_ops(e + a * x, f + d * (1 - y), ang) + cs[m.end():])
pdf.save(DST, object_stream_mode=pikepdf.ObjectStreamMode.generate); print('\nsaved', DST)
