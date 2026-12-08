#!/usr/bin/env python3
"""Yevrozabor sahnasida ustunlarni (stoykalarni) boshqa rangga bo'yash (2026-12-08, egasi: «o'rtasidagi stoykalar sal boshqacharoq
rangda bo'ladi»). Bozordagi beton yevrozaborlarda panel tabiiy beton/oq, ustun va qalpoq — bo'yalgan kontrast rang.

    python3 ustun_rang.py <sahna.jpg> <niqob.png> <chiqish.jpg> <hex rang>

Niqob — o'sha kamera bilan `fence.html?…&mask=1` render (ustun + qalpoq oq, qolgani qora; fence_batch.sh dagi CAM bilan).
Rang yorug'lik/soya saqlangan holda almashtiriladi: yangi = rang × (L / L_ustun_yorug'), beton teksturasi qoladi. AI yo'q.
"""
import sys
import numpy as np
from PIL import Image, ImageFilter
from scipy.ndimage import gaussian_filter


def srgb2lin(x): return np.where(x <= 0.04045, x / 12.92, ((x + 0.055) / 1.055) ** 2.4)
def lin2srgb(x): return np.where(x <= 0.0031308, x * 12.92, 1.055 * np.power(np.clip(x, 0, None), 1 / 2.4) - 0.055)


DETAIL = 0.35


def recolor(scene, mask, hexcol):
    a = np.asarray(scene.convert('RGB')).astype(np.float32) / 255
    m = np.asarray(mask.convert('L').filter(ImageFilter.GaussianBlur(0.6))).astype(np.float32) / 255
    lin = srgb2lin(a)
    L = lin @ np.array([0.2126, 0.7152, 0.0722], np.float32)
    sel = m > 0.9
    ref = np.percentile(L[sel], 85)                     # ustunning quyosh tushgan yuzi
    # beton teksturasidagi tik chiziqlar bo'yalgandan keyin «yog'och»ga o'xshab qolardi — mayda detal kontrasti 35% ga
    # tushiriladi (yuzlar orasidagi yorug'/soya farqi — katta masshtab — saqlanadi)
    Lb = gaussian_filter(L * m, 5); mb = gaussian_filter(m, 5)
    Ls = np.where(mb > 0.05, Lb / np.maximum(mb, 1e-3), L)
    L = Ls + DETAIL * (L - Ls)
    tgt = srgb2lin(np.array([int(hexcol[i:i + 2], 16) for i in (0, 2, 4)], np.float32) / 255)
    new = tgt[None, None, :] * (L / ref)[..., None]
    out = lin * (1 - m[..., None]) + new * m[..., None]
    return Image.fromarray((lin2srgb(out).clip(0, 1) * 255 + 0.5).astype(np.uint8))


if __name__ == '__main__':
    s, mk, o, c = sys.argv[1:5]
    recolor(Image.open(s), Image.open(mk), c.lstrip('#')).save(o, quality=95, subsampling=0)
