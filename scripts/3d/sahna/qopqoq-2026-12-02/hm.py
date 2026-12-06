# «Soty» qopqoqlari (2026-12-02): egasining surati (IMG_3945 / IMG_3948, to'g'rilangan ustdan ko'rinish) bo'yicha
# o'lchangan naqshdan quyma balandlik xaritasi. Chiqish: $SAHNA_ASSETS/tex/qq_<nom>.bin (float32, mm) + .json.
# O'lchamlar TAXMINIY (surat masshtabsiz): olti burchak katagi bir xil deb olingan (uchidan uchiga 70 mm).
import numpy as np, json, os, sys
from scipy.ndimage import gaussian_filter
OUT = os.environ.get('SAHNA_ASSETS', '/tmp/scn') + '/tex'
PX = float(os.environ.get('QQ_PX', '0.6'))   # mm / piksel

# Olti burchak (plan, mm): eves bo'ylab uchidan uchiga 2*HT, tekis qirra 2*HF, ko'ndalang 2*HA. Panjara: (HT+HF, HA)
HT, HF, HA = 35.0, 20.0, 22.0
KS = (HT - HF) / HA
GW, GD = 5.0, 2.8          # ariqcha (chok) yarim kengligi va chuqurligi

def hexgroove(u, w, w0):
    """u — eves bo'ylab, w — evesdan ichkariga (plan). Qaytaradi: chok bo'yicha pasayish (mm, manfiy)."""
    best = np.full(u.shape, 1e9); dist = np.zeros(u.shape)
    P = HT + HF
    i0 = np.floor(u / P).astype(int)
    for di in (-1, 0, 1, 2):
        i = i0 + di
        cu = i * P
        off = np.where(i % 2 == 0, 0.0, -HA)
        k0 = np.floor((w - w0 - off) / (2 * HA)).astype(int)
        for dk in (-1, 0, 1, 2):
            cw = w0 + off + (k0 + dk) * 2 * HA
            du, dw = np.abs(u - cu), np.abs(w - cw)
            g = np.maximum(dw / HA, (du + KS * dw) / HT)
            # ichki masofa chegaraga (mm)
            d = np.minimum(HA - dw, (HT - du - KS * dw) / np.sqrt(1 + KS * KS))
            sel = g < best
            best = np.where(sel, g, best); dist = np.where(sel, d, dist)
    dist = np.clip(dist, 0, None)
    t = np.clip(dist / GW, 0, 1)
    s = t * t * (3 - 2 * t)
    return -GD * (1 - s) ** 1.3

def piramida():
    S, FL, E, TH = 450.0, 37.5, 30.0, np.tan(np.radians(20))
    a = S / 2; RB = [0, 60.4, 106.0, 149.4, 189.2, 225.0]; BD = 31.7; D0, D1 = 4.0, 12.0
    n = int(round((S + 2 * FL) / PX)) + 1
    c = (np.arange(n) - (n - 1) / 2) * PX
    x, y = np.meshgrid(c, c)
    r = np.maximum(np.abs(x), np.abs(y))
    inside = r <= a
    h = E + (a - r) * TH
    # olti burchaklar — har bir yuzada o'z koordinatasi (u — eves bo'ylab, w — evesdan)
    top = np.abs(y) >= np.abs(x)
    u = np.where(top, x, y); w = a - r
    h += hexgroove(u, w, 14.3)
    # diagonal tasma: pog'onali «tom cherepitsasi», markazda X
    bdist = np.minimum(np.abs(x - y), np.abs(x + y)) / np.sqrt(2)
    band = np.clip((BD + 0.7 - bdist) / 1.4, 0, 1)     # silliq chegara (to'r zinapoyasi chiqmasin)
    k = np.clip(np.searchsorted(RB, r, side='right') - 1, 0, len(RB) - 2)
    r0, r1 = np.array(RB)[k], np.array(RB)[k + 1]
    f = (r - r0) / (r1 - r0)
    raise_ = np.where(k == 0, D0 + 2.0 + (D1 - D0 - 2.0) * f, D0 + (D1 - D0) * f)
    hb = E + (a - r) * TH + raise_
    h = h * (1 - band) + hb * band
    return dict(name='piramida', h=h, inside=inside, n=[n, n], px=PX, body=[S, S], flange=FL, E=E)

def ikki_qiya():
    W, L, FLx, FLy, E, TH = 320.0, 640.0, 41.0, 33.0, 30.0, np.tan(np.radians(24))
    a = W / 2; BD = 29.3; SEG = 64.0; D0, D1 = 5.0, 8.5
    nx = int(round((W + 2 * FLx) / PX)) + 1; ny = int(round((L + 2 * FLy) / PX)) + 1
    x, y = np.meshgrid((np.arange(nx) - (nx - 1) / 2) * PX, (np.arange(ny) - (ny - 1) / 2) * PX)
    inside = (np.abs(x) <= a) & (np.abs(y) <= L / 2)
    h = E + (a - np.abs(x)) * TH
    h += hexgroove(y, a - np.abs(x), 18.0)
    band = np.clip((BD + 0.7 - np.abs(x)) / 1.4, 0, 1)
    f = ((y + L / 2) / SEG) % 1.0
    xr = np.sqrt(x * x + 9.0 ** 2) - 9.0          # tepasi yumaloq
    hb = E + (a - xr) * TH + D1 - (D1 - D0) * f    # +y tomonga pog'ona (bir-birining ustiga chiqqan konyok)
    h = h * (1 - band) + hb * band
    return dict(name='ikki_qiya', h=h, inside=inside, n=[nx, ny], px=PX, body=[W, L], flange=[FLx, FLy], E=E)

for g in (piramida(), ikki_qiya()):
    h = np.where(g['inside'], g['h'], 0.0)
    # quyma yuzasi: mayda yumaloqlash (vakuum qolip radiusi)
    # normallashgan konvolyutsiya: chetdagi qiymat tashqaridagi nol bilan aralashmasin (yon devor qirrasi tik qoladi)
    msk = g['inside'].astype(float)
    hp = np.where(g['inside'], gaussian_filter(h, 0.9 / PX) / np.maximum(gaussian_filter(msk, 0.9 / PX), 1e-6), 0.0)
    # qolip: bo'shliq = -h, ichki devor qirralari ~2 mm radius
    mold = -gaussian_filter(h, 1.6 / PX)
    nm = g['name']
    hp.astype('<f4').tofile(f'{OUT}/qq_{nm}_p.bin'); mold.astype('<f4').tofile(f'{OUT}/qq_{nm}_m.bin')
    meta = {k: v for k, v in g.items() if k not in ('h', 'inside')}
    meta['hmax'] = float(hp.max())
    json.dump(meta, open(f'{OUT}/qq_{nm}.json', 'w'))
    print(nm, g['n'], 'hmax', round(float(hp.max()), 1))
