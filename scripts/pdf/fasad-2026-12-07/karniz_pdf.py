#!/usr/bin/env python3
"""Fasad qolip katalogi, karniz betlari (35–39): profil chizmasi, «изделие» va sahna qolip suratidagi profildan
(2026-12-07, egasi: «karnizlarda chizma va natija qolipga mos emas»). Kirish: scripts/3d/sahna/karniz-2026-12-07/.

  python3 karniz_pdf.py <kirish MAX.pdf> <chiqish.pdf> <render papkasi: sk/<KOD>.png, cast_<KOD>.jpg, scene_<KOD>.jpg>
Sahna rasmi tik (1700×2394) — betning o'ng yarmini to'liq qoplaydi (cm qayta yoziladi).
"""
import io, re, sys
import pikepdf
from pikepdf import Name
from PIL import Image
SRC, DST, R = sys.argv[1:4]
# 2026-12-08 (egasi): sahna = egasining asl renderi («after»), generatsiya qilingan sahna QO'YILMAYDI — faqat chizma va изделие.
SAHNA = False
PAGES = {35: 'KRN-005', 36: 'KRN-007', 37: 'KRN-006', 38: 'KRN-008', 39: 'KRN-010'}


def jpeg(im, q=96):
    b = io.BytesIO(); im.convert('RGB').save(b, 'JPEG', quality=q, subsampling=0, optimize=True); return b.getvalue()


def put(xo, im):
    xo.write(jpeg(im), filter=Name.DCTDecode); xo.Width, xo.Height = im.size
    xo.ColorSpace = Name.DeviceRGB; xo.BitsPerComponent = 8
    for k in ('/DecodeParms', '/SMask', '/Decode'):
        if k in xo: del xo[k]


pdf = pikepdf.open(SRC)
for pn, code in PAGES.items():
    pg = pdf.pages[pn - 1]
    xs = {str(n): o for n, o in pg.Resources.XObject.items() if o.get('/Subtype') == '/Image'}
    by = {(int(o.Width), int(o.Height)): (n, o) for n, o in xs.items()}
    sk = [o for (w, h), (n, o) in by.items() if (w, h) == (900, 900)][0]
    ins = [o for (w, h), (n, o) in by.items() if w == h and w in (640, 1400)][0]
    sn, sc = [(n, o) for (w, h), (n, o) in by.items() if w > 2000 and h < 1600][0]
    put(sk, Image.open(f'{R}/sk/{code}.png'))
    put(ins, Image.open(f'{R}/cast_{code}.jpg'))
    if SAHNA:
        new = Image.open(f'{R}/scene_{code}.jpg'); put(sc, new)
        st = pg.Contents if not isinstance(pg.Contents, pikepdf.Array) else pg.Contents[0]
        cs = st.read_bytes()
        clip = re.search(rb'q\s+([\d.]+) 0 ([\d.]+) ([\d.]+) re\s+W\*\s+n\s+q\s+[-\d. ]+ cm[^Q]*?' + re.escape(sn.encode()) + rb' Do', cs)
        x0, w, h = (float(v) for v in clip.groups())
        old = re.search(rb'([-\d.]+ 0 0 [-\d.]+ [-\d.]+ [-\d.]+) cm([^Q]*?)' + re.escape(sn.encode()) + rb' Do', cs[clip.start():])
        a = clip.start() + old.start(1); b = clip.start() + old.end(1)
        cs = cs[:a] + f'{w:.4f} 0 0 -{h:.4f} {x0:.4f} {h:.4f}'.encode() + cs[b:]
        st.write(cs)
    print(pn, code, 'ok', flush=True)
pdf.save(DST, object_stream_mode=pikepdf.ObjectStreamMode.generate)
print('saved', DST)
