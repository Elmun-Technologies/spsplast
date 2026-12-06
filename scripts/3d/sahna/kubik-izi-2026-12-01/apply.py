import cv2, numpy as np, json, sys
src, dst, thr, k = sys.argv[1], sys.argv[2], int(sys.argv[3]), float(sys.argv[4])
SQUARE = len(sys.argv) > 5 and sys.argv[5] == 'square'   # naqsh cho'zilmasin: katak ichida kvadrat bo'lib turadi
im = cv2.imread(src); H, W = im.shape[:2]
pat = np.load('pat.npy'); S = pat.shape[0]
lab = cv2.cvtColor(im, cv2.COLOR_BGR2LAB); hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV)
m = ((lab[..., 0] > thr) & (hsv[..., 1] < 90)).astype(np.uint8) * 255
m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
n, lb, st, cen = cv2.connectedComponentsWithStats(m)
def order(p):
    p = np.array(p, np.float32); s = p.sum(1); d = p[:, 0] - p[:, 1]
    return np.array([p[s.argmin()], p[d.argmax()], p[s.argmax()], p[d.argmin()]], np.float32)
Q = []
for i in range(1, n):
    x, y, w, h, a = st[i]
    if a < 100 or y < 0.04 * H: continue
    cnt = cv2.findContours((lb == i).astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)[0][0]
    hull = cv2.convexHull(cnt); sol = a / max(cv2.contourArea(hull), 1)
    ap = cv2.approxPolyDP(hull, 0.04 * cv2.arcLength(hull, True), True)
    if len(ap) != 4 or sol < 0.9: continue
    b = dict(l=x <= 2, t=y <= 2, r=x + w >= W - 2, b=y + h >= H - 2)
    comp = lb == i
    er = cv2.erode(comp.astype(np.uint8), np.ones((5, 5), np.uint8)).astype(bool)
    sd = float(lab[..., 0][er].std()) if er.sum() > 20 else 99.0
    Q.append(dict(i=i, p=order(ap.reshape(4, 2)), a=a, cy=cen[i][1], cx=cen[i][0], bd=b, sd=sd, L=float(lab[..., 0][comp].mean())))
full = [q for q in Q if not any(q['bd'].values())]
# maydon ~ y bo'yicha (perspektiva): kvadratik moslash, keskin farqlilarni tashlash
ys = np.array([q['cy'] for q in full]); ar = np.sqrt([q['a'] for q in full])
co = np.polyfit(ys, ar, 2)
keep = [q for q in full if 0.6 < np.sqrt(q['a']) / np.polyval(co, q['cy']) < 1.6]
SD = np.median([q['sd'] for q in keep]); LL = np.median([q['L'] for q in keep])
keep = [q for q in keep if q['sd'] < 1.6 * SD + 2 and q['L'] > LL - 12]
print('topildi', len(Q), 'to‘liq', len(full), 'qoldi', len(keep))
# chetda kesilganlar: eng yaqin to'liq kvadrat shakli bilan tiklash
for q in Q:
    if not any(q['bd'].values()): continue
    if np.sqrt(q['a']) / np.polyval(co, q['cy']) < 0.25 or np.sqrt(q['a']) / np.polyval(co, q['cy']) > 1.3: continue
    if q['sd'] > 1.6 * SD + 2 or q['L'] < LL - 12: continue
    nb = min(keep, key=lambda z: (z['cx'] - q['cx']) ** 2 + (z['cy'] - q['cy']) ** 2)
    P = q['p'].copy(); R = nb['p']; bd = q['bd']
    if bd['b'] and not bd['t']:   # ust qirra ishonchli -> pastini qo'shnidan
        sc = np.linalg.norm(P[1] - P[0]) / np.linalg.norm(R[1] - R[0])
        P[3] = P[0] + (R[3] - R[0]) * sc; P[2] = P[1] + (R[2] - R[1]) * sc
    elif bd['t'] and not bd['b']:
        sc = np.linalg.norm(P[2] - P[3]) / np.linalg.norm(R[2] - R[3])
        P[0] = P[3] + (R[0] - R[3]) * sc; P[1] = P[2] + (R[1] - R[2]) * sc
    elif bd['l'] and not bd['r']:
        sc = np.linalg.norm(P[2] - P[1]) / np.linalg.norm(R[2] - R[1])
        P[0] = P[1] + (R[0] - R[1]) * sc; P[3] = P[2] + (R[3] - R[2]) * sc
    elif bd['r'] and not bd['l']:
        sc = np.linalg.norm(P[3] - P[0]) / np.linalg.norm(R[3] - R[0])
        P[1] = P[0] + (R[1] - R[0]) * sc; P[2] = P[3] + (R[2] - R[3]) * sc
    else: continue
    pm = np.zeros((H, W), np.uint8); cv2.fillConvexPoly(pm, P.astype(np.int32), 1)
    comp = lb == q['i']; inside = (pm.astype(bool) & comp).sum() / comp.sum()
    if inside < 0.8: continue
    keep.append(dict(p=P, a=q['a'], cy=q['cy'], cx=q['cx'], bd=bd))
out = im.astype(np.float32); vis = im.copy()
for q in keep:
    P = q['p']; c = P.mean(0); P = c + (P - c) * 0.97
    if SQUARE:
        w_ = (np.linalg.norm(P[1] - P[0]) + np.linalg.norm(P[2] - P[3])) / 2; h_ = (np.linalg.norm(P[3] - P[0]) + np.linalg.norm(P[2] - P[1])) / 2
        Hq = cv2.getPerspectiveTransform(np.array([[0, 0], [1, 0], [1, 1], [0, 1]], np.float32), P.astype(np.float32))
        if h_ > w_: r = w_ / h_; sub = [[0, .5 - r / 2], [1, .5 - r / 2], [1, .5 + r / 2], [0, .5 + r / 2]]
        else: r = h_ / w_; sub = [[.5 - r / 2, 0], [.5 + r / 2, 0], [.5 + r / 2, 1], [.5 - r / 2, 1]]
        P = cv2.perspectiveTransform(np.array([sub], np.float32), Hq)[0]
    side = np.mean([np.linalg.norm(P[i] - P[(i + 1) % 4]) for i in range(4)])
    if not np.isfinite(side) or side < 8 or cv2.contourArea(P.astype(np.float32)) < 40: continue
    sig = max(0.6 * S / side - 0.5, 0)
    hp = cv2.GaussianBlur(pat, (0, 0), sig) if sig > 0.3 else pat
    Mh = cv2.getPerspectiveTransform(np.array([[0, 0], [S, 0], [S, S], [0, S]], np.float32), P.astype(np.float32))
    wv = cv2.warpPerspective(hp, Mh, (W, H), flags=cv2.INTER_LINEAR, borderValue=0)
    msk = (lb[np.clip(int(q['cy']), 0, H - 1), np.clip(int(q['cx']), 0, W - 1)])
    region = cv2.dilate((lb == msk).astype(np.uint8), np.ones((3, 3), np.uint8)).astype(np.float32) if msk else 1.0
    out *= (1 + k * wv * region)[..., None]
    cv2.polylines(vis, [P.astype(np.int32)], True, (0, 255, 0), 2)
out = np.clip(out, 0, 255).astype(np.uint8)
cv2.imwrite(dst, out, [cv2.IMWRITE_JPEG_QUALITY, 95])
cv2.imwrite(dst + '.vis.jpg', cv2.resize(vis, (W // 2, H // 2)))
