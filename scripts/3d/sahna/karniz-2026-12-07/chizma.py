#!/usr/bin/env python3
"""Katalogdagi «Профиль, мм» chizmasi (900×900, eski chizma uslubida) — profil.json dan.
  python3 chizma.py <chiqish papkasi>   → <papka>/<KOD>.png
"""
import json, os, sys
from PIL import Image, ImageDraw, ImageFont
H = os.path.dirname(os.path.abspath(__file__))
P = json.load(open(os.path.join(H, 'profil.json')))
FONT = '/usr/share/fonts/opentype/inter/Inter-Regular.otf'
BG, FILL, EDGE, DIM, TXT, TTL = (244, 239, 233), (46, 42, 39), (21, 17, 16), (149, 141, 130), (88, 81, 73), (139, 132, 122)
SS = 4  # supersampling


def draw(code, W, D, pts, out):
    S = 900 * SS
    im = Image.new('RGB', (S, S), BG); d = ImageDraw.Draw(im)
    s = min(540 / W, 330 / D) * SS
    ph, pw = W * s, D * s
    x0 = round(485 * SS - pw / 2) if pw > 260 * SS else 388 * SS
    y0 = round(450 * SS - ph / 2)
    poly = [(x0, y0)] + [(x0 + z * s, y0 + t * s) for t, z in pts] + [(x0, y0 + ph)]
    d.polygon(poly, fill=FILL, outline=EDGE, width=3 * SS)
    lw = 2 * SS
    vx = x0 - 62 * SS
    d.line([(vx, y0), (vx, y0 + ph)], fill=DIM, width=lw)
    for y in (y0, y0 + ph): d.line([(vx - 12 * SS, y), (x0 - 4 * SS, y)], fill=DIM, width=lw)
    hy = y0 + ph + 55 * SS
    d.line([(x0, hy), (x0 + pw, hy)], fill=DIM, width=lw)
    for x in (x0, x0 + pw): d.line([(x, hy - 10 * SS), (x, hy + 10 * SS)], fill=DIM, width=lw)
    f = ImageFont.truetype(FONT, 44 * SS)
    lab = f'{W:g}'
    tw = d.textbbox((0, 0), lab, font=f); tl = Image.new('RGBA', (tw[2] + 8 * SS, tw[3] + 8 * SS), (0, 0, 0, 0))
    ImageDraw.Draw(tl).text((4 * SS, 0), lab, font=f, fill=TXT); tl = tl.rotate(90, expand=True)
    im.paste(tl, (round(vx - 24 * SS - tl.width), round(y0 + ph / 2 - tl.height / 2)), tl)
    lab = f'{D:g}'; bb = d.textbbox((0, 0), lab, font=f)
    d.text((x0 + pw / 2 - (bb[2] - bb[0]) / 2, hy + 18 * SS), lab, font=f, fill=TXT)
    d.text((57 * SS, 50 * SS), 'Профиль, мм', font=ImageFont.truetype(FONT, 34 * SS), fill=TTL)
    im.resize((900, 900), Image.LANCZOS).save(os.path.join(out, f'{code}.png'))


if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    for k, v in P.items(): draw(k, v['W'], v['D'], v['pts'], out)
    print('ok', list(P))
