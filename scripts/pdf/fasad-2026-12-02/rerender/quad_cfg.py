"""Product render posed so its front face lands on a given image quad (PnP)."""
import json, sys, numpy as np, cv2
from cfg import model_matrix
name, out, Wc, Hc, quad, f = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), json.loads(sys.argv[5]), float(sys.argv[6])
extra = json.loads(sys.argv[7]) if len(sys.argv) > 7 else {}
meta = json.load(open(f'r/data/{name}/meta.json')); L, W = meta['L'], meta['W']
K = np.array([[f, 0, Wc / 2], [0, f, Hc / 2], [0, 0, 1.]])
obj = np.array([[-L/2, -W/2, 0], [L/2, -W/2, 0], [L/2, W/2, 0], [-L/2, W/2, 0]], float)
ok, r, t = cv2.solvePnP(obj, np.array(quad, float), K, None, flags=cv2.SOLVEPNP_IPPE)
pr, _ = cv2.projectPoints(obj, r, t, K, None); print('reproj', np.abs(pr.reshape(-1, 2) - np.array(quad)).max().round(2))
R, _ = cv2.Rodrigues(r); t = t.ravel()
fovy = float(np.degrees(2 * np.arctan(Hc / 2 / f)))
cen = (np.diag([1, -1, -1.]) @ t).tolist()
cfg = dict(name=name, fovy=fovy, center=cen, keyDir=[-0.62, 0.62, 0.48], keyI=3.6, shR=3, envI=0.45, exposure=1.15, moldT=55,
           mats={'prod': dict(color='#dccab0', rough=0.92, env=0.55, ao=1.0)}, pieces=[dict(kind='prod', mat='prod', M=model_matrix(R, t).T.ravel().tolist())])
cfg.update(extra); json.dump(cfg, open(f'r/data/{out}.json', 'w'))
