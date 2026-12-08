#!/usr/bin/env python3
"""Sokol sahnalari saytga (2026-12-07): devor — SPS termopanellari, yer — SPS bruschatkasi.
  python3 sokol_sayt.py <rasm papkasi: new_sl001.png … new_s650.png>
"""
import os, sys
from PIL import Image
R = os.path.abspath(os.path.join(os.path.dirname(__file__), '../../..')); OUT = R + '/public/catalog/2027'; SRC = sys.argv[1]
TAY = {'sl-001': 'sl-001-75x50-sokol', 'sl-002': 'sl-002-75x40-sokol', 'sl-003': 'sl-003-60x40-sokol', 'sl-004': 'sl-004-80x60-sokol'}


def jpg(im, dst): im.save(dst, 'JPEG', quality=95, subsampling=0, optimize=True)


def webp(im, dst, w, q):
    im = im.copy(); im.thumbnail((w, w), Image.LANCZOS); im.save(dst, 'WEBP', quality=q, method=6)


for k, slug in TAY.items():
    im = Image.open(f"{SRC}/new_{k.replace('-', '')}.png").convert('RGB')
    if os.path.isdir(f'{R}/public/3d/{k}'): jpg(im, f'{R}/public/3d/{k}/r_04.jpg')
    webp(im, f'{OUT}/tayyor-{slug}-tayyor-fasad.webp', 2600, 92)
    for suf, w, q in (('scene-3d', 2600, 92), ('scene-sm-3d', 720, 88)):
        p = f'{OUT}/fasad_dekor-{slug}-{suf}.webp'
        if os.path.exists(p) and k in ('sl-001', 'sl-003'): webp(im, p, w, q)   # statik (pipeline jobi yo'q)
jpg(Image.open(f'{SRC}/new_s650.png').convert('RGB'), f'{R}/media-src/live/sokol-sahna.jpg')
print('ok')
