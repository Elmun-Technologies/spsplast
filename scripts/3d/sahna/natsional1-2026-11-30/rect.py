"""Qolip tubidagi naqshni to'g'rilash (gomografiya) + simmetriya bo'yicha burchaklarni aniqlashtirish."""
import sys, json, cv2, numpy as np
from scipy.optimize import minimize

def edge_map(gray):
    g = cv2.GaussianBlur(gray.astype(np.float32), (0, 0), 1.2)
    gx = cv2.Sobel(g, cv2.CV_32F, 1, 0, ksize=3); gy = cv2.Sobel(g, cv2.CV_32F, 0, 1, ksize=3)
    mag = np.hypot(gx, gy)
    loc = cv2.GaussianBlur(mag, (0, 0), 14) + 4.0
    return np.clip(mag / loc, 0, 4)

def warp(img, corners, w, h, pad=0):
    dst = np.float32([[pad, pad], [w - 1 - pad, pad], [w - 1 - pad, h - 1 - pad], [pad, h - 1 - pad]])
    H = cv2.getPerspectiveTransform(np.float32(corners), dst)
    return cv2.warpPerspective(img, H, (w, h), flags=cv2.INTER_AREA if img.shape[0] > h * 2 else cv2.INTER_LINEAR)

def sym_score(E, mode):
    a = (E - E.mean()) / (E.std() + 1e-6)
    if mode == 'd2':   # ikki o'q bo'yicha ko'zgu (10 qirrali yulduz kvadrat ichida)
        return float((a * a[:, ::-1]).mean()) + float((a * a[::-1, :]).mean())
    s = sum(float((a * np.rot90(a, k)).mean()) for k in (1, 2, 3))
    if mode == 'd4':
        s += float((a * a[:, ::-1]).mean()) + float((a * a.T).mean())
    return s

def refine(gray, corners, n=384, mirror='c4', span=14, wh=None):
    c0 = np.float32(corners).ravel()
    def f(p):
        E = edge_map(warp(gray, (c0 + p).reshape(4, 2), *(wh or (n, n))))
        E = E[8:-8, 8:-8]
        return -sym_score(E, mirror)
    best = np.zeros(8); fb = f(best)
    for it in range(3):
        r = minimize(f, best, method='Powell', options={'xtol': 0.2, 'ftol': 1e-4, 'maxfev': 500}, bounds=[(-span, span)] * 8)
        if r.fun < fb: best, fb = r.x, r.fun
    return (c0 + best).reshape(4, 2), -fb

if __name__ == '__main__':
    src, out, n = sys.argv[1], sys.argv[2], int(sys.argv[3])
    corners = [tuple(map(float, a.split(','))) for a in sys.argv[4:8]]
    mirror = sys.argv[8] if len(sys.argv) > 8 else 'c4'
    ratio = float(sys.argv[9]) if len(sys.argv) > 9 else 1.0   # balandlik / en
    im = cv2.imread(src); gray = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
    wh = (384, int(384 * ratio))
    print('boshlang\'ich', sym_score(edge_map(warp(gray, corners, *wh))[8:-8, 8:-8], mirror))
    c, s = refine(gray, corners, mirror=mirror, wh=wh)
    print('aniqlangan', np.round(c, 1).tolist(), 'ball', round(s, 3))
    cv2.imwrite(out + '.png', warp(im, c, n, int(n * ratio)))
    json.dump(c.tolist(), open(out + '.json', 'w'))
