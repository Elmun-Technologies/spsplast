import numpy as np, cv2
from scipy.optimize import least_squares
def fit1d(y0, ys, cell):
    best = None
    for n0 in range(0, 60):
        def res(p):
            a, c, phi = p
            Y = phi + cell * (n0 + np.arange(len(ys)))
            return (a * Y) / (c * Y + 1) + y0 - np.array(ys)
        s = least_squares(res, [0.3, 0.0, cell / 2], bounds=([0.01, -1e-3, 0], [5, 1e-2, cell]))
        e = np.sqrt(np.mean(s.fun ** 2))
        if best is None or e < best[0]: best = (e, n0, s.x)
    return best
def ymap(y0, p, Y): a, c, phi = p; return a * Y / (c * Y + 1) + y0
def H_from(TL, TR, BLl, BRl, pl, pr, Wp, Ybig=4000.0):
    ex = lambda P, Q, y: P[0] + (Q[0] - P[0]) * (y - P[1]) / (Q[1] - P[1])
    yl = ymap(TL[1], pl, Ybig); yr = ymap(TR[1], pr, Ybig)
    dst = np.float32([TL, TR, [ex(TL, BLl, yl), yl], [ex(TR, BRl, yr), yr]])
    src = np.float32([[0, 0], [Wp, 0], [0, Ybig], [Wp, Ybig]])
    return cv2.getPerspectiveTransform(src, dst).astype(float)
