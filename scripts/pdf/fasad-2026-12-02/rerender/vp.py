import numpy as np, cv2
def lines(path, minlen=400):
    a = cv2.imread(path, 0); e = cv2.Canny(cv2.GaussianBlur(a, (3, 3), 0), 40, 120)
    ls = np.array(cv2.HoughLinesP(e, 1, np.pi / 720, 200, minLineLength=minlen, maxLineGap=8)).reshape(-1, 4).astype(float)
    return ls
def vp(ls):
    # least-squares intersection of homogeneous lines
    A = []
    for x1, y1, x2, y2 in ls:
        l = np.cross([x1, y1, 1], [x2, y2, 1]); l /= np.hypot(l[0], l[1]); A.append(l)
    A = np.array(A); _, _, vt = np.linalg.svd(A); v = vt[-1]; return v / v[2] if abs(v[2]) > 1e-12 else v
def H_metric(V1, V2, c, TL, TR, Wp):
    f2 = -np.dot(V1[:2] - c, V2[:2] - c); f = np.sqrt(f2)
    K = np.array([[f, 0, c[0]], [0, f, c[1]], [0, 0, 1.]]); Ki = np.linalg.inv(K)
    r1 = Ki @ V1; r1 /= np.linalg.norm(r1); r2 = Ki @ V2; r2 /= np.linalg.norm(r2)
    # orient: r1 toward TL->TR, r2 downward (image y increasing at TL)
    tl = Ki @ np.array([TL[0], TL[1], 1.]); tr = Ki @ np.array([TR[0], TR[1], 1.])
    # X axis: points TL + s*r1 ; solve depth of TL (lambda) and s so that lambda*tl + Wp*r1 ∝ tr
    # unknowns lam, mu: lam*tl + Wp*r1 = mu*tr
    for sgn in (1, -1):
        A = np.stack([tl, -tr], 1); b = -Wp * sgn * r1
        sol, *_ = np.linalg.lstsq(A, b, rcond=None); lam, mu = sol
        if lam > 0 and mu > 0: r1 = sgn * r1; break
    t = lam * tl
    if (K @ (t + 100 * r2))[1] / (K @ (t + 100 * r2))[2] < TL[1]: r2 = -r2
    H = K @ np.stack([r1, r2, t], 1)
    return H / H[2, 2], f
