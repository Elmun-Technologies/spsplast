import numpy as np, cv2, json, sys
from pnp import W, H
F = 6000.0
LAY = {
 '120x40': {'black': [[607,200],[1702,216],[1640,703],[544,660]],
            'white': [[525,728],[1628,796],[1565,1293],[463,1179]],
            'prod':  [[457,1263],[1509,1382],[1456,1798],[405,1643]]},
  '50x50': {'black': [[421,206],[1037,215],[936,983],[293,925]],
            'white': [[1084,222],[1814,227],[1721,1042],[979,979]],
            'prod':  [[644,1023],[1257,1065],[1163,1774],[538,1721]]},
}
def poses(Q, dims, f=F):
    K = np.array([[f,0,W/2],[0,f,H/2],[0,0,1.]]); out = {}
    for k, q in Q.items():
        L, Wd = dims[k]
        obj = np.array([[-L/2,-Wd/2,0],[L/2,-Wd/2,0],[L/2,Wd/2,0],[-L/2,Wd/2,0]], float)
        ok, r, t = cv2.solvePnP(obj, np.array(q, float), K, None, flags=cv2.SOLVEPNP_IPPE)
        R, _ = cv2.Rodrigues(r); out[k] = (R, t.ravel())
    return out
def model_matrix(R, t):
    Fm = np.diag([1,-1,-1.]); S = np.diag([1,-1,-1.])
    M = np.eye(4); M[:3,:3] = Fm @ R @ S; M[:3,3] = Fm @ t
    return M
def build(name, lay, rim, out, extra={}):
    meta = json.load(open(f'r/data/{name}/meta.json'))
    L, Wd = meta['L'], meta['W']
    dims = {'black': (L+2*rim, Wd+2*rim), 'white': (L+2*rim, Wd+2*rim), 'prod': (L, Wd)}
    P = poses(LAY[lay], dims)
    # shared rotation for consistent lighting: average rotation
    pieces = []
    for k, kind in (('black','mold'),('white','mold'),('prod','prod')):
        R, t = P[k]; pieces.append(dict(kind=kind, mat=k, M=model_matrix(R, t).T.ravel().tolist()))
    cen = np.mean([np.diag([1,-1,-1.]) @ P[k][1] for k in P], 0)
    fovy = float(np.degrees(2*np.arctan(H/2/F)))
    cfg = dict(name=name, fovy=fovy, center=cen.tolist(), keyDir=[-0.6, 0.7, 0.5], keyI=3.8, shR=5,
               envI=0.42, exposure=1.0, moldT=55,
               mats={'black': dict(color='#111112', rough=0.2, clear=0.6, clearR=0.12, env=1.6, ao=1.0, rimColor='#b8b8b8', rimRough=0.45, sideColor='#9a9a9a'),
                     'white': dict(color='#e2e2df', rough=0.42, env=0.9, ao=1.0),
                     'prod':  dict(color='#bba48a', rough=0.92, env=0.55, ao=1.0)},
               pieces=pieces)
    cfg.update(extra)
    json.dump(cfg, open(f'r/data/{out}.json','w'))
    return cfg
if __name__ == '__main__':
    name, lay, out = sys.argv[1], sys.argv[2], sys.argv[3]
    extra = json.loads(sys.argv[4]) if len(sys.argv) > 4 else {}
    c = build(name, lay, 45.0, out, extra); print('fovy', c['fovy'], 'center', c['center'])
