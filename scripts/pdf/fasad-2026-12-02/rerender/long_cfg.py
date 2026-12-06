"""One piece (mould or product) of a long profile panel posed by PnP on a page quad whose LONG side runs TL->BL
(e.g. PL-004 p47: the mould lies along the page diagonal).  f is searched for the lowest reprojection error.
usage: long_cfg.py <name> <out> <Wc> <Hc> '<quad TL,TR,BR,BL>' mold|prod '<extra json>'"""
import json, sys, numpy as np, cv2
from cfg import model_matrix
name, out, Wc, Hc, quad, kind = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), np.array(json.loads(sys.argv[5]), float), sys.argv[6]
extra = json.loads(sys.argv[7]) if len(sys.argv) > 7 else {}
meta = json.load(open(f'r/data/{name}/meta.json'))
L, W = (meta['L'] + 2 * meta['rim'], meta['W'] + 2 * meta['rim']) if kind == 'mold' else (meta['L'], meta['W'])
# proper rotation (no mirror): model +x along TL->BL, model +y along TR->TL
obj = np.array([[-L/2, W/2, 0], [-L/2, -W/2, 0], [L/2, -W/2, 0], [L/2, W/2, 0]], float)
best = None
for f in np.geomspace(0.6 * Wc, 12 * Wc, 120):
    K = np.array([[f, 0, Wc / 2], [0, f, Hc / 2], [0, 0, 1.]])
    ok, r, t = cv2.solvePnP(obj, quad, K, None, flags=cv2.SOLVEPNP_IPPE)
    pr, _ = cv2.projectPoints(obj, r, t, K, None); e = np.abs(pr.reshape(-1, 2) - quad).mean()
    if best is None or e < best[0]: best = (e, f, r, t)
e, f, r, t = best; cx, cy = Wc / 2, Hc / 2
if 'f' in extra:   # designer renders are often cropped off-centre: fixed f, free principal point (8 eq., 8 unknowns)
    from scipy.optimize import least_squares
    f = float(extra.pop('f'))
    def res(p):
        K = np.array([[f, 0, p[0]], [0, f, p[1]], [0, 0, 1.]]); pr, _ = cv2.projectPoints(obj, p[2:5], p[5:8], K, None)
        return (pr.reshape(-1, 2) - quad).ravel()
    K = np.array([[f, 0, Wc / 2], [0, f, Hc / 2], [0, 0, 1.]]); ok, r, t = cv2.solvePnP(obj, quad, K, None, flags=cv2.SOLVEPNP_IPPE)
    sol = least_squares(res, np.r_[Wc / 2, Hc / 2, r.ravel(), t.ravel()]); cx, cy = sol.x[:2]; r = sol.x[2:5]; t = sol.x[5:8]; e = np.abs(sol.fun).max()
print('f', round(f), 'pp', round(cx), round(cy), 'reproj', round(e, 2))
R, _ = cv2.Rodrigues(r); t = t.ravel()
FW, FH = 2 * max(cx, Wc - cx), 2 * max(cy, Hc - cy)
fovy = float(np.degrees(2 * np.arctan(FH / 2 / f)))
cen = (np.diag([1, -1, -1.]) @ t).tolist()
mats = {'mold': dict(color='#e8e2cc', rough=0.35, env=0.9, ao=1.0), 'prod': dict(color='#e3d2b4', rough=0.92, env=0.55, ao=1.0)}
cfg = dict(name=name, fovy=fovy, center=cen, keyDir=[-0.6, 0.7, 0.5], keyI=3.6, shR=4, envI=0.5, exposure=1.0, moldT=55,
           mats={kind: mats[kind]}, pieces=[dict(kind=kind, mat=kind, M=model_matrix(R, t).T.ravel().tolist())])
if abs(cx - Wc / 2) > 0.5 or abs(cy - Hc / 2) > 0.5:
    cfg['aspect'] = FW / FH; cfg['offset'] = [FW, FH, FW / 2 - cx, FH / 2 - cy, Wc, Hc]
for k, v in extra.items():
    if k == 'mats': cfg['mats'][kind].update(v.get(kind, {}))
    else: cfg[k] = v
json.dump(cfg, open(f'r/data/{out}.json', 'w'))
