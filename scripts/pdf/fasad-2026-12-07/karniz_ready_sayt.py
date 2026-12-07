#!/usr/bin/env python3
"""/ready tayyor karnizlar (KRN-005/006/007/008/010): rasm qolip suratidagi profildan (2026-12-07) — qolip sahifasi va
ikkala PDF bilan bir manba. Avval katalog agentining boshqa profilli renderi turgan edi.

  python3 karniz_ready_sayt.py <render papkasi: tileL_<KOD>.png, scene_<KOD>.jpg>
tayyor-<slug>-scene.webp (2000, shaffof, 6% chet) + -scene-sm.webp (600); tayyor-<slug>-fasad.webp — tik sahnadan
yotiq kesma (1700×1088, karniz markazda). Fayl nomlari o'zgarmaydi → baza sync kerak emas.
"""
import os, sys
from PIL import Image
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'extract'))
from cutout_2027 import encode_webp  # noqa: E402 (ImageMagick WebP'da -quality ni e'tiborsiz qoldiradi)
R = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
OUT = os.path.join(R, 'public', 'catalog', '2027')
SRC = sys.argv[1]
SLUG = {'KRN-005': 'krn-005-35x120-karniz', 'KRN-006': 'krn-006-50x120-karniz', 'KRN-007': 'krn-007-35x120-karniz',
        'KRN-008': 'krn-008-30x120-karniz', 'KRN-010': 'krn-010-20x120-karniz', 'KRN-004-35': 'krn-004-35x120-karniz'}
PAD = 0.06
# 2026-12-08 (egasi): sahna = egasining asl renderi («after»), generatsiya qilingan sahna QO'YILMAYDI — faqat chizma va изделие.
SAHNA = False
tmp = '/tmp/karniz_ready.png'
for k, s in SLUG.items():
    if os.path.exists(f'{SRC}/sq_{k}.jpg'):  # 2026-12-08: studiya renderi o'z foni bilan, kesilmagan
        sq = Image.open(f'{SRC}/sq_{k}.jpg').convert('RGB')
        for size, suf in ((2000, 'scene'), (600, 'scene-sm')):
            sq.resize((size, size), Image.LANCZOS).save(tmp); encode_webp(['convert', tmp], f'{OUT}/tayyor-{s}-tayyor-{suf}.webp', 90)
        continue
    im = Image.open(f'{SRC}/tileL_{k}.png').convert('RGBA'); im = im.crop(im.getchannel('A').getbbox())
    for size, suf in ((2000, 'scene'), (600, 'scene-sm')):
        inner = round(size * (1 - 2 * PAD)); q = min(inner / im.width, inner / im.height)
        r = im.resize((round(im.width * q), round(im.height * q)), Image.LANCZOS)
        c = Image.new('RGBA', (size, size), (0, 0, 0, 0)); c.alpha_composite(r, ((size - r.width) // 2, (size - r.height) // 2))
        c.save(tmp); encode_webp(['convert', tmp], f'{OUT}/tayyor-{s}-tayyor-{suf}.webp', 90)
    if not SAHNA: continue
    sc = Image.open(f'{SRC}/scene_{k}.jpg').convert('RGB')
    w = sc.width; h = round(w * 0.64)
    # karniz qatori: tik sahnada kadr markazidan biroz yuqorida — eng ko'p chet bor yotiq tasma atrofida
    import numpy as np
    g = np.asarray(sc.convert('L'), float); e = np.abs(np.diff(g, axis=0)).mean(1)
    band = np.convolve(e, np.ones(200) / 200, 'same'); cy = int(np.argmax(band[300:-300]) + 300)
    y0 = max(0, min(sc.height - h, cy - h // 2))
    sc.crop((0, y0, w, y0 + h)).save(tmp); encode_webp(['convert', tmp], f'{OUT}/tayyor-{s}-tayyor-fasad.webp', 92)
    print(k, 'fasad kesma y', y0, flush=True)
os.remove(tmp)
