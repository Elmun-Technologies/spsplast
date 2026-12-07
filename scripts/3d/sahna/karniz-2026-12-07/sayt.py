#!/usr/bin/env python3
"""Sayt rasmlari (karnizlar): sahna → public/3d/<id>/r_04.jpg (build_images_2027.py undan *-scene-3d.webp yasaydi),
«изделие» (shaffof render) → public/catalog/2027/fasad_dekor-<slug>-mahsulot-3d.webp (1200 px kvadrat, 7% chet, q90).
  python3 sayt.py <render papkasi: scene_<KOD>.jpg, tile_<KOD>.png>
"""
import os, sys
from PIL import Image
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.abspath(os.path.join(H, '../../../..'))
SRC = sys.argv[1]
# 2026-12-08 (egasi): sahna = egasining asl renderi («after»), generatsiya qilingan sahna QO'YILMAYDI — faqat chizma va изделие.
SAHNA = False
SLUG = {'KRN-005': 'krn-005-35x120-karniz', 'KRN-006': 'krn-006-50x120-karniz', 'KRN-007': 'krn-007-35x120-karniz',
        'KRN-008': 'krn-008-30x120-karniz', 'KRN-010': 'krn-010-20x120-karniz'}
for k, slug in SLUG.items():
    if SAHNA: Image.open(f'{SRC}/scene_{k}.jpg').convert('RGB').save(f'{R}/public/3d/{k.lower()}/r_04.jpg', 'JPEG', quality=95, subsampling=0, optimize=True)
    if os.path.exists(f'{SRC}/sq_{k}.jpg'):  # 2026-12-08: studiya renderi o'z foni bilan, kesilmagan
        c = Image.open(f'{SRC}/sq_{k}.jpg').convert('RGB').resize((1200, 1200), Image.LANCZOS)
    else:
        im = Image.open(f'{SRC}/tile_{k}.png').convert('RGBA'); im = im.crop(im.getchannel('A').getbbox())
        side = round(max(im.size) / 0.86); c = Image.new('RGBA', (side, side), (0, 0, 0, 0))
        c.alpha_composite(im, ((side - im.width) // 2, (side - im.height) // 2))
        c = c.resize((1200, 1200), Image.LANCZOS)
    dst = f'{R}/public/catalog/2027/fasad_dekor-{slug}-mahsulot-3d.webp'
    assert os.path.exists(dst), dst
    c.save(dst, 'WEBP', quality=90, method=6, alpha_quality=100)
    print(k, 'ok')
