#!/usr/bin/env python3
"""Tayyor fasad mahsulotlari: fonsiz kesmalar (bizning renderlar, shaftoli rang + kulrang kesim) egasining studiya
renderlaridagi KREM tusga keltiriladi, so'ng `studiya_2026_12_25.py compose()` bilan o'sha studiyaga qo'yiladi (2026-12-25).
Shakl va relyef o'zgarmaydi — faqat yorqinlik → rang jadvali (egasining 40 ta renderidan olingan). AI yo'q.

  python3 scripts/extract/studiya_krem_2026_12_25.py /tmp/asl/public/catalog/2027 [filtr]
"""
import glob, os, re, sys
import cv2
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import studiya_2026_12_25 as S

SKIP = re.compile(r'f2[3-6]-|skameyka|s0\d-')


def ramp():
    acc = np.zeros((256, 3)); n = np.zeros(256)
    for f in sorted(glob.glob(os.path.join(S.SRC, 'tayyor-*-tayyor-scene.webp'))):
        im = cv2.imread(f, cv2.IMREAD_UNCHANGED)
        if im.shape[2] == 4: continue
        im = cv2.resize(im, (500, 500), interpolation=cv2.INTER_AREA); b, r = im[..., 0].astype(int), im[..., 2].astype(int)
        p = im[cv2.erode(((r - b) > 14).astype(np.uint8), np.ones((3, 3))) > 0]; L = np.clip(p @ np.array([.114, .587, .299]), 0, 255).astype(int)
        np.add.at(acc, L, p); np.add.at(n, L, 1)
    ok = n > 150; x = np.arange(256)[ok]; y = acc[ok] / n[ok][:, None]; c = np.stack([np.polyfit(x, y[:, k] / np.maximum(x, 1), 2, w=np.sqrt(n[ok])) for k in range(3)])
    g = np.arange(256.); g2 = np.clip(g, x.min(), x.max()); return np.clip(np.stack([np.polyval(c[k], g2) * g for k in range(3)], 1), 0, 255)


def krem(im, T, PL=False):
    a = im[..., 3]; c = im[..., :3].astype(np.float32); L = c @ np.float32([.114, .587, .299]); m = a > 200
    # 8-bitli tekis yuza cho'zilganda pog'ona bermasin: yumshoq qism float'da silliqlanadi, qirralar qoladi
    B = cv2.bilateralFilter(cv2.copyMakeBorder(L.astype(np.float32), 0, 0, 0, 0, 0), 0, 5, 6); L = np.where(m, B, L)
    sat = c.max(2) - c.min(2); plank = cv2.morphologyEx(((L > 205) & (sat < 9) & m).astype(np.uint8), cv2.MORPH_CLOSE, np.ones((5, 5)))
    lo, mid, hi = np.percentile(L[m & (plank == 0)], (2, 60, 99.5)); lo = min(lo, hi - 60); t = np.clip((L - lo) / max(hi - lo, 1), 0, 1.03)
    med = np.clip((mid - lo) / max(hi - lo, 1), .2, .97); t = np.clip(t, 1e-4, None) ** np.clip(np.log(.78) / np.log(med), .45, 1.9)  # asosiy yuza egasining renderidagi yorqinlikda
    # tekis yuza ham hajmli ko'rinsin: chapdan o'ngga/pastga yengil yorug'lik pasayishi
    H, W = L.shape; ys, xs = np.where(m); gx = (np.arange(W) - xs.min()) / max(np.ptp(xs), 1); gy = (np.arange(H) - ys.min()) / max(np.ptp(ys), 1)
    fall = 1 - .035 * np.clip(gx, 0, 1)[None, :] - .045 * np.clip(gy, 0, 1)[:, None]
    q = (166 + 80 * t) * fall; q = np.clip(q, 0, 254); i = q.astype(int); f = (q - i)[..., None]; o = T[i] * (1 - f) + T[i + 1] * f
    if not PL: plank[:] = 0  # SL-004 qirrasidagi yaltirash planka emas
    pl = cv2.GaussianBlur(plank.astype(np.float32), (0, 0), 1)[..., None]; return np.dstack([np.clip(o * (1 - pl) + c * pl + np.random.default_rng(3).uniform(0, 1, L.shape)[..., None], 0, 255).astype(np.uint8), a])


if __name__ == '__main__':
    S.SRC = sys.argv[1]; flt = sys.argv[2] if len(sys.argv) > 2 else ''; T = ramp(); print('tus', T[[130, 170, 210, 240]].round().tolist()); n = 0
    for f in sorted(glob.glob(os.path.join(S.SRC, 'tayyor-*-tayyor-scene.webp'))):
        name = os.path.basename(f); im = cv2.imread(f, cv2.IMREAD_UNCHANGED)
        if im.shape[2] == 3 or SKIP.search(name[7:]) or flt not in name: continue
        res = S.compose(krem(im, T, bool(re.search('krn-009|fsd-013', name)))); S.save(res, os.path.join(S.OUT, name), 1800); S.save(res, os.path.join(S.OUT, name.replace('-scene', '-scene-sm')), 720)
        for q in glob.glob(os.path.join(S.OUT, '*-' + name[7:-len('-tayyor-scene.webp')] + '-mahsulot*.webp')): S.save(res, q, 1400)
        n += 1
    print(n, 'ta rasm')
