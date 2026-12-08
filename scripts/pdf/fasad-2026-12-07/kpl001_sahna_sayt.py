#!/usr/bin/env python3
"""KPL-001 sahnasi saytda (2026-12-09, egasi: «natija noto'g'ri»): nalichnik (PL-009) sahnasi — etagida aynan shu baza —
strelka bazaga. Qolip katalogi 52-beti bilan bir xil (patch_2tekshiruv.py).   python3 kpl001_sahna_sayt.py <qolip MAX.pdf>"""
import math, os, shutil, sys
import numpy as np, pikepdf
from pikepdf import PdfImage
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from strelka import _homography, draw_arrow, L
R = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
sys.path.insert(0, os.path.join(R, 'scripts', 'extract'))
from cutout_2027 import encode_webp
TIP = (0.425, 0.787, 188)
PDF = pikepdf.open(sys.argv[1]); pg = PDF.pages[46]
o = [v for k, v in pg.Resources.XObject.items() if v.get('/Subtype') == '/Image' and (int(v.Width), int(v.Height)) not in {(2520, 3552), (744, 744), (900, 900), (1400, 1400)}][0]
src = np.asarray(PdfImage(o).as_pil_image().convert('RGB')); H, W = src.shape[:2]
upx = 1756.25 / W; a = math.radians(TIP[2]); x, y = TIP[0] * W, TIP[1] * H
tail = (x + math.cos(a) * L / upx, y + math.sin(a) * L / upx)
A, B = 'pl-009-18x120-nalichnik', 'kpl-001-15-kapitel-baza'
PAIRS = [(f'public/3d/pl-009/r_04.jpg', f'public/3d/kpl-001/r_04.jpg'),
         (f'public/catalog/2027/tayyor-{A}-tayyor-fasad.webp', f'public/catalog/2027/tayyor-{B}-tayyor-fasad.webp'),
         (f'public/catalog/2027/fasad_dekor-{A}-scene-3d.webp', f'public/catalog/2027/fasad_dekor-{B}-scene-3d.webp'),
         (f'public/catalog/2027/fasad_dekor-{A}-scene-sm-3d.webp', f'public/catalog/2027/fasad_dekor-{B}-scene-sm-3d.webp')]
for s, t in PAIRS:
    im = Image.open(os.path.join(R, s)).convert('RGB'); Hm, inl = _homography(src, np.asarray(im))
    assert Hm is not None and inl >= 25, (s, inl)
    p = np.float32([[x, y, 1], [tail[0], tail[1], 1]]) @ Hm.T; p = p[:, :2] / p[:, 2:]; (tx, ty), (ex, ey) = p
    assert 0 <= tx < im.width and 0 <= ty < im.height, s
    out = draw_arrow(im, (tx, ty), (ex, ey), math.hypot(ex - tx, ey - ty) / L); dst = os.path.join(R, t)
    if t.endswith('.jpg'): out.save(dst, 'JPEG', quality=95, subsampling=0, optimize=True)
    else:
        tmp = '/tmp/strelka.png'; out.save(tmp); encode_webp(['convert', tmp], dst, 92); os.remove(tmp)
    print(t, im.size, f'inlier {inl}, uch {tx:.0f},{ty:.0f}', flush=True)
