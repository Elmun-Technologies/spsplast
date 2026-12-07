"""Suv belgili sahnani (`public/3d/<id>/r_04.jpg`) egasining toza asl renderi bilan almashtirish — xuddi shu kadrda (2026-12-08).

    python3 suv_belgisiz.py <public/3d/<id>/r_04.jpg> <toza manba.jpg> [chiqish.jpg]

Eski r_04 (1400 px, «STONE PROFY SERVISE» suv belgisi / strelka) va egasining asl renderi — bir render, kadri boshqa.
SIFT + RANSAC gomografiya bilan manba joriy kadrga o'tkaziladi (manbaning o'z zichligida, ≤ 2600 px), chetdagi
qoplanmagan qator/ustunlar kesiladi. AI ham, generatsiya ham yo'q — faqat geometrik moslash. Manba boshqa kadr
bo'lsa (inlier kam, zichlik g'alati) — butun manbani o'zini qo'ying (krn-011, krn-001, krn-004_18 shunday qilingan).
"""
import sys
import cv2
import numpy as np
from PIL import Image


def gray(a, mx=1600):
    s = mx / max(a.shape[:2])
    g = cv2.resize(a, (int(a.shape[1] * s), int(a.shape[0] * s)), interpolation=cv2.INTER_AREA)
    return cv2.cvtColor(g, cv2.COLOR_RGB2GRAY), s


def main():
    tgt, src = sys.argv[1], sys.argv[2]
    out_path = sys.argv[3] if len(sys.argv) > 3 else tgt
    T = np.array(Image.open(tgt).convert('RGB'))
    S = np.array(Image.open(src).convert('RGB'))
    gt, st = gray(T)
    gs, ss = gray(S)
    sift = cv2.SIFT_create(6000)
    kt, dt = sift.detectAndCompute(gt, None)
    ks, ds = sift.detectAndCompute(gs, None)
    m = cv2.BFMatcher().knnMatch(ds, dt, k=2)
    g = [a for a, b in (x for x in m if len(x) == 2) if a.distance < 0.7 * b.distance]
    H, mask = cv2.findHomography(np.float32([ks[a.queryIdx].pt for a in g]) / ss,
                                 np.float32([kt[a.trainIdx].pt for a in g]) / st, cv2.RANSAC, 3.0)
    dens = 1 / np.sqrt(abs(np.linalg.det(H[:2, :2])))
    if mask.sum() < 60 or not 0.5 < dens < 4:
        sys.exit(f'moslash ishonchsiz (inlier {int(mask.sum())}, zichlik {dens:.2f}) — butun manbani qo\'ying')
    k = min(max(1.0, dens), 2600 / max(T.shape[:2]))
    Hs = np.diag([k, k, 1]) @ H
    W, Hh = round(T.shape[1] * k), round(T.shape[0] * k)
    out = cv2.warpPerspective(S, Hs, (W, Hh), flags=cv2.INTER_LANCZOS4)
    cov = cv2.warpPerspective(np.full(S.shape[:2], 255, np.uint8), Hs, (W, Hh), flags=cv2.INTER_NEAREST) > 0
    y0, y1, x0, x1 = 0, Hh, 0, W
    while not cov[y0:y1, x0:x1].all():
        c = cov[y0:y1, x0:x1]
        i = int(np.argmax([(~c[0]).sum(), (~c[-1]).sum(), (~c[:, 0]).sum(), (~c[:, -1]).sum()]))
        if i == 0: y0 += 1
        elif i == 1: y1 -= 1
        elif i == 2: x0 += 1
        else: x1 -= 1
    Image.fromarray(out[y0:y1, x0:x1]).save(out_path, 'JPEG', quality=95, subsampling=0, optimize=True)
    print(out_path, int(mask.sum()), 'inlier', (x1 - x0, y1 - y0))


if __name__ == '__main__':
    main()
