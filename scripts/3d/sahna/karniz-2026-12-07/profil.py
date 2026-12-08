#!/usr/bin/env python3
"""Karniz profillari egasining qolip suratlaridan (2026-12-07, egasi: «chizmalar qolipga mos emas»).

traces.json — har surat uchun qolip uchidagi kesim chizig'i (rasm pikselida, ko'z bilan tekshirilgan) va
asos chizig'i (uchi yuzasi qolip bortiga tegadigan joy). Balandlik = asos chizig'idan tik masofa.
Eni (W) va chuqurligi (D) — katalogdagi o'lcham (suratdan mm o'lchab bo'lmaydi), shakl — suratdan.
Natija: profil.json  {kod: {W, D, pts: [[t_mm, z_mm], ...]}}  t — tepadan pastga (0..W), z — devordan (0..D).
"""
import json, os
import numpy as np
H = os.path.dirname(os.path.abspath(__file__))
T = json.load(open(os.path.join(H, 'traces.json')))
out = {}
for k, v in T.items():
    (bx0, by0), (bx1, by1) = v['base']
    sl = (by1 - by0) / (bx1 - bx0)
    pts = []
    for x, y in v['pts']:
        yb = by0 + sl * (x - bx0)
        t = (x - bx0) / (bx1 - bx0)
        if v['top'] == 'right': t = 1 - t
        pts.append([t, max(0.0, yb - y)])
    hmax = max(p[1] for p in pts)
    pts = [[min(max(t, 0), 1) * v['W'], h / hmax * v['D']] for t, h in pts]
    pts.sort(key=lambda p: p[0])
    # chetlar: tepada va pastda devorgacha
    if pts[0][0] > 0.5: pts.insert(0, [0.0, pts[0][1]])
    if pts[-1][0] < v['W'] - 0.5: pts.append([float(v['W']), pts[-1][1]])
    out[k] = {'W': v['W'], 'D': v['D'], 'pts': [[round(a, 1), round(b, 1)] for a, b in pts]}
json.dump(out, open(os.path.join(H, 'profil.json'), 'w'), indent=1)
print({k: len(v['pts']) for k, v in out.items()})
