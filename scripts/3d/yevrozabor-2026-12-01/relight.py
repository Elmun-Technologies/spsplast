# Tosh qoliplari (takrorlanmaydigan naqsh) uchun: soya tasmasini yorug'lik bo'yicha tiklash.
# Tasma ichidagi haqiqiy relyef saqlanadi — faqat soya (log-domen ko'paytuvchi) va u bilan pasaygan kontrast tuzatiladi.
import cv2, numpy as np
from scipy.sparse import diags, lil_matrix
from scipy.sparse.linalg import spsolve

def harmonic(P, b0, b1, step=4):
    """P ni [b0,b1] ustunlarida chetdagi qiymatlardan Laplace bo'yicha to'ldirish (past aniqlikda)."""
    h, w = P.shape
    x0, x1 = b0 - 8, b1 + 8
    sub = P[:, x0:x1]
    s = cv2.resize(sub, ((x1 - x0) // step, h // step), interpolation=cv2.INTER_AREA)
    hh, ww = s.shape
    # chegaralar: chap va o'ng ustun ma'lum, ichi noma'lum; yuqori/past — Neumann
    n = hh * (ww - 2); A = lil_matrix((n, n)); bvec = np.zeros(n)
    idx = lambda i, j: i * (ww - 2) + (j - 1)
    for i in range(hh):
        for j in range(1, ww - 1):
            k = idx(i, j); nb = 0
            for di, dj in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                ii, jj = i + di, j + dj
                if ii < 0 or ii >= hh: continue
                nb += 1
                if jj == 0 or jj == ww - 1: bvec[k] += s[ii, jj]
                else: A[k, idx(ii, jj)] = -1
            A[k, k] = nb
    sol = spsolve(A.tocsr(), bvec)
    s2 = s.copy(); s2[:, 1:ww - 1] = sol.reshape(hh, ww - 2)
    full = cv2.resize(s2, (x1 - x0, h), interpolation=cv2.INTER_CUBIC)
    out = P.copy(); out[:, x0:x1] = full
    return out

def relight(img, b0, b1, ysig=60, env=31):
    f = img.astype(np.float32) + 1
    lg = np.log(f)
    g = lg.mean(2)
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (env, env))
    P = cv2.morphologyEx(g, cv2.MORPH_CLOSE, k)       # yuza (plato) sathi, chuqurchalar olib tashlangan
    P = cv2.GaussianBlur(P, (0, 0), 3)
    Hm = harmonic(P, b0, b1)
    O = P - Hm                                        # soya ofseti (<=0)
    O = cv2.GaussianBlur(O, (0, 0), sigmaX=3, sigmaY=ysig)
    O[:, :b0 - 8] = 0; O[:, b1 + 8:] = 0
    O = cv2.GaussianBlur(O, (0, 0), sigmaX=4, sigmaY=1)
    lg2 = lg - O[..., None]
    # rang (ko'kish soya) — kanal ofsetlari ham xuddi shunday
    for c in range(3):
        d = lg2[..., c] - lg2.mean(2)
        Pd = cv2.GaussianBlur(d, (0, 0), 15)
        Hd = harmonic(Pd, b0, b1, step=8)
        Od = cv2.GaussianBlur(Pd - Hd, (0, 0), sigmaX=4, sigmaY=ysig); Od[:, :b0 - 8] = 0; Od[:, b1 + 8:] = 0
        lg2[..., c] -= cv2.GaussianBlur(Od, (0, 0), 4, sigmaY=1)
    # kontrast: tasmadagi mayda detal amplitudasini atrofga tenglash
    g2 = lg2.mean(2); hp = g2 - cv2.GaussianBlur(g2, (0, 0), 4)
    e = cv2.GaussianBlur(np.abs(hp), (0, 0), sigmaX=6, sigmaY=ysig)
    eh = harmonic(e, b0, b1, step=8)
    r = np.clip(eh / np.maximum(e, 1e-4), 0.5, 1.6)
    m = np.zeros_like(r); m[:, b0:b1] = 1; m = cv2.GaussianBlur(m, (0, 0), 8)
    r = 1 + (r - 1) * m
    lg2 = lg2 + (hp * (r - 1))[..., None]
    return np.clip(np.exp(lg2) - 1, 0, 255).astype(np.uint8)

def rowfix(img, b0, b1, win=121, e=24):
    """Gorizontal chiziqli qoliplar uchun qoldiq: har qatorda tasma ichi chap/o'ng chetdan chiziqli interpolyatsiyaga
    keltiriladi; farq x bo'yicha median (tor vertikal choklarga sezgir emas) bilan olinadi."""
    from scipy.ndimage import median_filter
    L = np.log(img.astype(np.float32) + 1)
    x0, x1 = b0 - e, b1 + e
    lv = np.median(L[:, b0 - e - 20:b0 - e], axis=1); rv = np.median(L[:, b1 + e:b1 + e + 20], axis=1)
    t = (np.arange(x0, x1) - x0) / (x1 - x0)
    I = lv[:, None, :] * (1 - t)[None, :, None] + rv[:, None, :] * t[None, :, None]
    R = L[:, x0:x1] - I
    Rm = median_filter(R, size=(1, win, 1), mode='nearest')
    Rm = cv2.GaussianBlur(Rm, (0, 0), sigmaX=2, sigmaY=1.5)
    tap = np.clip(np.minimum(t, 1 - t) / 0.12, 0, 1)
    L[:, x0:x1] -= Rm * tap[None, :, None]
    return np.clip(np.exp(L) - 1, 0, 255).astype(np.uint8)
