# Oq qoliplardagi vertikal soya tasmasini (tom ustuni soyasi / orqadagi ustun) olib tashlash.
# Tasma o'rni shu qolipning o'zidan (takrorlanuvchi davr yoki ko'zgu nusxa) olinadi va Poisson bilan
# chegarasiz qo'yiladi: yorug'lik tasma tashqarisidagi soyasiz chetlarga moslanadi.
# Ishlatish: python3 deseam.py <in.png> <out.png> <name>   (r1c -> r1d)
import cv2, numpy as np, sys, json
# name: [(b0,b1, {opts})...]  koordinatalar 4000x1096 (r1c) da
BANDS = {
 'kamen_mozaika_oq': [(2690, 2920, {})],
 'koltsa_past_oq':   [(2690, 3010, {}), (2410, 2560, {})],
 'milli_labirint_oq':[(2755, 2965, {})],
 'milli_orta_oq':    [(2715, 2945, {'only': 'flip'})],
 'naqsh_tor_oq':     [(2690, 3010, {}), (2410, 2540, {})],
 'plitnyak_oq':      [(2690, 2950, {})],
 'qoya_tosh_oq':     [(2740, 2960, {})],
 'reyka_oq':         [(2835, 2975, {})],
}
M = 90      # chet (moslash) kengligi, px
F = 24      # Poisson niqobi tasmadan tashqariga chiqadigan qism

def struct(img):
    g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY).astype(np.float32)
    s = g - cv2.GaussianBlur(g, (0, 0), 10)
    return s / (np.std(s) + 1e-6)

def search(S, b0, b1, flip, excl, rows=None):
    """eng yaxshi (dx,dy): manba ustunlari x+dx (flip: W-1-(x)+dx)"""
    h, w = S.shape
    src = S[:, ::-1] if flip else S
    L = np.r_[b0 - M:b0, b1:b1 + M]           # chetdagi ustunlar (target)
    r0, r1 = rows if rows else (40, h - 40)
    T = S[r0:r1, L]
    best = (1e18, 0, 0)
    xs = (w - 1 - np.arange(w)) if flip else np.arange(w)
    for dy in range(-20, 21, 4):
        for dx in range(-(b0 - M) + 20, w - (b1 + M) - 20, 4):
            # manbadagi ustunlar (asl rasm koordinatasida) tasma/istisno bilan kesishmasin
            sx0 = b0 - M + dx; sx1 = b1 + M + dx
            orig = xs[[sx0, sx1 - 1]]
            lo, hi = orig.min(), orig.max()
            if any(not (hi < e0 - 20 or lo > e1 + 20) for e0, e1 in excl): continue
            Ssrc = src[r0 + dy:r1 + dy, L + dx]
            c = np.mean((T - Ssrc) ** 2)
            if c < best[0]: best = (c, dx, dy)
    # aniqlash
    c0, dx0, dy0 = best
    for dy in range(dy0 - 4, dy0 + 5):
        for dx in range(dx0 - 4, dx0 + 5):
            Ssrc = src[r0 + dy:r1 + dy, L + dx]
            if Ssrc.shape != T.shape: continue
            c = np.mean((T - Ssrc) ** 2)
            if c < best[0]: best = (c, dx, dy)
    return best

def fill(img, b0, b1, flip, dx, dy):
    h, w = img.shape[:2]
    src = img[:, ::-1] if flip else img
    # manbani maqsad koordinatasiga siljitish
    Mx = np.float32([[1, 0, dx], [0, 1, dy]])
    shifted = cv2.warpAffine(src, Mx, (w, h), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REFLECT)
    mask = np.zeros((h, w), np.uint8); mask[3:h - 3, b0 - F:b1 + F] = 255
    c = ((b0 - F + b1 + F) // 2, h // 2)
    out = cv2.seamlessClone(shifted, img, mask, c, cv2.NORMAL_CLONE)
    return out

def run(img, name, log=None):
    bands = BANDS.get(name, [])
    excl = [(b0, b1) for b0, b1, _ in bands]
    for b0, b1, o in bands:
        S = struct(img)
        h2 = cv2.resize(S, (S.shape[1] // 2, S.shape[0] // 2), interpolation=cv2.INTER_AREA)
        res = []
        for flip in {'flip': (True,), 'shift': (False,)}.get(o.get('only'), (False, True)):
            c, dx, dy = search(h2, b0 // 2, b1 // 2, flip, [(a // 2, b // 2) for a, b in excl])
            res.append((c, flip, dx * 2, dy * 2))
        res.sort(); c, flip, dx, dy = res[0]
        if 'force' in o: flip, dx, dy = o['force']
        # to'liq o'lchamda aniqlash
        S2 = S; L = np.r_[b0 - M:b0, b1:b1 + M]; src = S2[:, ::-1] if flip else S2
        best = (1e18, dx, dy)
        for ddy in range(dy - 3, dy + 4):
            for ddx in range(dx - 3, dx + 4):
                a = S2[40:-40, L]; bb = src[40 + ddy:S2.shape[0] - 40 + ddy, L + ddx]
                if bb.shape != a.shape: continue
                cc = np.mean((a - bb) ** 2)
                if cc < best[0]: best = (cc, ddx, ddy)
        _, dx, dy = best
        img = fill(img, b0, b1, flip, dx, dy)
        msg = f'{name} band {b0}-{b1}: flip={flip} dx={dx} dy={dy} cost={best[0]:.3f} (alts {[(round(r[0],3),r[1],r[2]*1) for r in res]})'
        print(msg)
        if log is not None: log.append(msg)
    return img

if __name__ == '__main__':
    i, o, n = sys.argv[1:4]
    im = cv2.imread(i)
    cv2.imwrite(o, run(im, n))
