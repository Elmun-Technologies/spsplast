#!/usr/bin/env python3
"""Fasad konstruktori: devor asoslari va yelim fakturalari -> public/3d/fasad-lego/devor-<kalit>[-n|-k].webp

Manba: Poly Haven (CC0 1.0, https://polyhaven.com/license) 1K diff + nor_gl JPG'lari. Repoda faqat tayyor WebP turadi.
  python3 scripts/3d/fasad-lego/walls.py <papka>   # papkada: <nom>.jpg (diff) va <nom>_n.jpg (nor_gl)
Penoblok fakturasi Poly Haven'da yo'q: silliq suvoq fakturasiga 600x200 mm bloklar choki chizilgan (2,4 x 2,4 m).
Fakturaning haqiqiy eni (mm) — src/components/lego/walls.ts dagi `mm`.
"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter

SRC = Path(sys.argv[1])
OUT = Path(__file__).resolve().parents[3] / 'public/3d/fasad-lego'
N = 1024

def load(n):
    return np.asarray(Image.open(SRC / f'{n}.jpg').convert('RGB').resize((N, N), Image.LANCZOS)).astype(np.float32) / 255

def tone(a, target, sat=1.0, contrast=1.0):
    """O'rtacha rang `target` ga keltiriladi, faktura (yorug'lik farqi) saqlanadi."""
    g = a.mean(2, keepdims=True)
    a = g + (a - g) * sat
    m = a.mean((0, 1), keepdims=True)
    return np.clip(np.array(target, np.float32) / 255 + (a - m) * contrast, 0, 1)

def save(name, c, n):
    Image.fromarray((np.clip(c, 0, 1) * 255).round().astype(np.uint8)).save(OUT / f'devor-{name}.webp', quality=80, method=6)
    n = Image.fromarray((np.clip(n, 0, 1) * 255).round().astype(np.uint8))
    n.resize((768, 768), Image.LANCZOS).save(OUT / f'devor-{name}-n.webp', quality=76, method=6)

def grid(w, h, joint, shift, depth):
    """Blok choklari: (chuqurlik 0..1, normal). w/h — bir fakturadagi bloklar soni."""
    y, x = np.mgrid[0:N, 0:N].astype(np.float32)
    ch, cw = N / h, N / w
    row = np.floor(y / ch)
    xx = (x + (row % 2) * cw * shift) % cw
    d = np.minimum(np.minimum(xx, cw - xx), np.minimum(y % ch, ch - y % ch))
    k = np.clip(1 - d / joint, 0, 1)
    k = np.asarray(Image.fromarray((k * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.8))).astype(np.float32) / 255
    gx = (np.roll(k, -1, 1) - np.roll(k, 1, 1)) * depth
    gy = (np.roll(k, -1, 0) - np.roll(k, 1, 0)) * depth
    nn = np.dstack([gx, -gy, np.ones_like(k)])
    nn /= np.linalg.norm(nn, axis=2, keepdims=True)
    return k[..., None], nn

def add_n(a, b):
    v = np.dstack([(a[..., 0] * 2 - 1) + b[..., 0], (a[..., 1] * 2 - 1) + b[..., 1], (a[..., 2] * 2 - 1) * b[..., 2]])
    v /= np.linalg.norm(v, axis=2, keepdims=True)
    return v * 0.5 + 0.5

save('samon', tone(load('clay_block_wall'), (150, 116, 80), 1.0, 1.15), load('clay_block_wall_n'))
save('gisht', tone(load('red_brick'), (146, 88, 68), 0.78, 1.05), load('red_brick_n'))
save('suvoq', tone(load('plaster_grey_04'), (150, 149, 144), 0.5, 1.0), load('plaster_grey_04_n'))
k, nn = grid(4, 12, 3.2, 0.5, 2.2)
rng = np.random.default_rng(4)
blk = np.kron(rng.normal(0, 0.018, (12, 4)), np.ones((N // 12 + 1, N // 4)))[:N, :N, None]
c = tone(load('plastered_wall'), (206, 208, 206), 0.4, 1.3) + blk
save('penoblok', c * (1 - k) + np.array([0.60, 0.61, 0.61], np.float32) * k, add_n(load('plastered_wall_n'), nn))
save('shlakoblok', tone(load('concrete_block_wall'), (118, 117, 114), 0.35, 1.25), load('concrete_block_wall_n'))
save('osb', tone(load('oriented_strand_board'), (188, 146, 92), 1.0, 1.0), load('oriented_strand_board_n'))
save('yelim', tone(load('patterned_clay_plaster'), (128, 129, 130), 0.1, 1.5), load('patterned_clay_plaster_n'))
for n in ('samon', 'gisht', 'suvoq', 'penoblok', 'shlakoblok', 'osb'):
    Image.open(OUT / f'devor-{n}.webp').crop((0, 0, 460, 460)).resize((112, 112), Image.LANCZOS).save(OUT / f'devor-{n}-k.webp', quality=88, method=6)
