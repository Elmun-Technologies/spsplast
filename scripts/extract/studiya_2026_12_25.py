#!/usr/bin/env python3
"""Tayyor mahsulot rasmlarini BITTA och studiyaga keltirish (2026-12-25, egasi: «atrofi qoracha, ramka ichida ramka»).

Ikki xil rasm bor edi: egasining studiya renderi (o'z och fonida, tepa-pastida chiziqli to'ldirma bilan 2000×2000) va
fonsiz kesma. Kartochkada ular grafit fon ustida `contain` bilan turardi — och rasm atrofida qora hoshiya chiqardi.
Endi hammasi bir xil: och studiya foni, mahsulot kadrning ~84% ini oladi, sayt uni `cover` bilan ko'rsatadi (`isStudioImage`).

* fonli render — qayta chizilmaydi: mahsulot atrofidan kvadrat kesiladi; kesim asl kadrdan chiqsa, chiziqli to'ldirma
  silliq fon bilan almashtiriladi;
* fonsiz kesma — shu renderlardan olingan silliq fon ustiga yumshoq soya bilan qo'yiladi. AI yo'q, mahsulot pikseli o'zgarmaydi.

Ishlatish: python3 scripts/extract/studiya_2026_12_25.py <asl WebP papkasi> [filtr]
Asl papka — 2026-12-25 gacha bo'lgan nusxa: `git archive 17bc880 public/catalog/2027 | tar x -C /tmp/asl`.
"""
import glob
import os
import re
import sys

import cv2
import numpy as np
from PIL import Image

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(ROOT, "public/catalog/2027")
FILL_W, FILL_H = 0.84, 0.80
# Asl renderning kadri kvadrat ichida: 2000 px da 290…1710-qatorlar (qolgani — chetki qator takrori).
TOP, BOT = 0.1475, 0.8525
SKIP = re.compile(r"skameyka.*-tayyor-scene")  # skameykalar haqiqiy suratda (`-foto`), bu kesmalar ko'rsatilmaydi


def product_mask(bgr):
    """Krem mahsulot (R > B) va oq perforatsiyali plankalar; fon doim ko'kish-kulrang (R <= B)."""
    b, r = bgr[..., 0].astype(np.int16), bgr[..., 2].astype(np.int16)
    m = (((r - b) > 7) | (bgr.min(2) > 238)).astype(np.uint8)
    n = max(3, bgr.shape[0] // 300)
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((n, n), np.uint8))
    k, lab, st, _ = cv2.connectedComponentsWithStats(m)
    keep = np.isin(lab, [i for i in range(1, k) if st[i, 4] > bgr.shape[0] ** 2 * 0.0004])
    return keep.astype(np.uint8)


def clean_bands(bgr):
    """Tepa-pastdagi vertikal chiziqli to'ldirma → silliq fon (asl kadr ichiga yumshoq o'tadi)."""
    n = bgr.shape[0]
    t, b, f = int(TOP * n) + 6, int(BOT * n) - 6, int(0.03 * n)
    out = bgr.copy()
    for edge, sgn in ((t, 1), (b, -1)):
        rows = bgr[edge:edge + 24] if sgn > 0 else bgr[edge - 24:edge]
        line = cv2.GaussianBlur(rows.mean(0, keepdims=True).astype(np.float32), (0, 0), n * 0.08, borderType=cv2.BORDER_REPLICATE)
        for i in range(f):  # o'tish zonasi
            y = edge + sgn * i
            w = 1 - i / f
            w = w * w * (3 - 2 * w)
            out[y] = np.clip(bgr[y] * (1 - w) + line[0] * w + 0.5, 0, 255)
        rng = np.random.default_rng(1)
        h = edge if sgn > 0 else n - edge
        band = np.repeat(line, h, 0) + rng.uniform(-0.6, 0.6, (h, n, 1)).astype(np.float32)
        band = np.clip(band + 0.5, 0, 255).astype(np.uint8)
        if sgn > 0:
            out[:edge] = band
        else:
            out[edge:] = band
    return out


def crop_opaque(bgr):
    n = bgr.shape[0]
    ys, xs = np.where(product_mask(bgr))
    x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
    s = int(min(n, max((x1 - x0) / FILL_W, (y1 - y0) / FILL_H)))
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    x = int(np.clip(cx - s / 2, 0, n - s))
    lo, hi = int(TOP * n) + 8, int(BOT * n) - 8 - s
    y = cy - s / 2
    y = int(np.clip(y, lo, hi)) if hi >= lo else int(np.clip(y, 0, n - s))
    src = bgr if hi >= lo else clean_bands(bgr)
    return src[y:y + s, x:x + s]


_poly = None


def studio(n):
    """Egasining renderlaridagi fonning silliq (2-tartibli) nusxasi."""
    global _poly
    if _poly is None:
        im = cv2.imread(os.path.join(SRC, "tayyor-tp-002-30x60-gladkiy-tayyor-scene.webp"))
        k = im.shape[0]
        im = im[int(TOP * k) + 8:int(BOT * k) - 8, int(TOP * k):int(BOT * k)]
        im = cv2.resize(im, (200, 200), interpolation=cv2.INTER_AREA)
        m = cv2.dilate(product_mask(cv2.resize(im, (800, 800))), np.ones((90, 90), np.uint8))
        m = cv2.resize(m, (200, 200), interpolation=cv2.INTER_NEAREST) == 0
        yy, xx = np.mgrid[0:200, 0:200] / 199.0
        a = np.stack([np.ones_like(xx), xx, yy, xx * yy, xx * xx, yy * yy], -1)
        _poly = np.linalg.lstsq(a[m], im[m].astype(np.float64), rcond=None)[0]
    yy, xx = np.mgrid[0:400, 0:400] / 399.0
    a = np.stack([np.ones_like(xx), xx, yy, xx * yy, xx * xx, yy * yy], -1)
    bg = cv2.resize((a @ _poly).astype(np.float32), (n, n), interpolation=cv2.INTER_CUBIC)
    return bg + np.random.default_rng(2).uniform(-0.6, 0.6, (n, n, 1)).astype(np.float32)


def compose(bgra, surface=False):
    al = bgra[..., 3]
    ys, xs = np.where(al > 8)
    c = bgra[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    h, w = c.shape[:2]
    if surface:  # devor surati (F26): kvadrat kesim, fon kerak emas
        s = min(h, w)
        return c[(h - s) // 2:(h - s) // 2 + s, (w - s) // 2:(w - s) // 2 + s, :3]
    n = int(max(w / FILL_W, h / (FILL_H + 0.06)))
    x, y = (n - w) // 2, int((n - h) * 0.46)
    a = np.zeros((n, n), np.float32)
    a[y:y + h, x:x + w] = c[..., 3] / 255.0
    q = cv2.resize(a, (500, 500), interpolation=cv2.INTER_AREA)
    sh = np.zeros_like(q)
    for dy, sg, op in ((0.010, 4, 0.30), (0.035, 14, 0.26)):
        t = cv2.warpAffine(q, np.float32([[1, 0, dy * 200], [0, 1, dy * 500]]), (500, 500))
        sh = 1 - (1 - sh) * (1 - op * cv2.GaussianBlur(t, (0, 0), sg))
    sh = cv2.resize(sh, (n, n), interpolation=cv2.INTER_CUBIC)[..., None]
    out = studio(n) * (1 - sh * np.float32([0.62, 0.66, 0.70]))  # soya fon tusida (sovuq kulrang)
    al3 = a[..., None]
    pr = np.zeros((n, n, 3), np.float32)
    pr[y:y + h, x:x + w] = c[..., :3]
    return np.clip(out * (1 - al3) + pr * al3 + 0.5, 0, 255).astype(np.uint8)


def save(bgr, dst, limit):
    n = bgr.shape[0]
    if n > limit:
        bgr = cv2.resize(bgr, (limit, limit), interpolation=cv2.INTER_AREA)
    Image.fromarray(cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)).save(dst, "WEBP", quality=90, method=6)


if __name__ == "__main__":
    SRC = sys.argv[1]
    flt = sys.argv[2] if len(sys.argv) > 2 else ""
    fs = sorted(glob.glob(os.path.join(SRC, "*-tayyor-scene*.webp")) + glob.glob(os.path.join(SRC, "*-mahsulot*.webp")))
    n = 0
    for f in fs:
        name = os.path.basename(f)
        if SKIP.search(name) or "-scene-sm" in name or flt not in name:
            continue
        im = cv2.imread(f, cv2.IMREAD_UNCHANGED)
        # Qolip sahifasidagi «quyma» rasmi — o'sha renderning kichik nusxasi: tiniqrog'i (tayyor mahsulotniki) bo'lsa, o'sha olinadi.
        big = os.path.join(SRC, re.sub(r"^[a-z_]+-(.+)-mahsulot-3d", r"tayyor-\1-tayyor-scene", name))
        if im.shape[2] == 3 and "-mahsulot" in name and os.path.exists(big):
            b = cv2.imread(big, cv2.IMREAD_UNCHANGED)
            im = b if b.shape[2] == 3 else im
        res = compose(im, "f26-korka-15-30-tayyor" in name) if im.shape[2] == 4 else crop_opaque(im)
        save(res, os.path.join(OUT, name), 1800 if "-scene" in name else 1400)
        sm = name.replace("-scene", "-scene-sm")
        if sm != name and os.path.exists(os.path.join(SRC, sm)):
            save(res, os.path.join(OUT, sm), 720)
        n += 1
    print(n, "ta rasm")
