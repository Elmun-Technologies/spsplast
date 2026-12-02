"""Frontal product render config: product fills a Wc x Hc canvas (near-orthographic)."""
import json, sys, numpy as np
from cfg import model_matrix
name, out, Wc, Hc = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
extra = json.loads(sys.argv[5]) if len(sys.argv) > 5 else {}
meta = json.load(open(f'r/data/{name}/meta.json')); L, W = meta['L'], meta['W']
f = 40000.0; tz = f * L / Wc
R = np.eye(3); t = np.array([0, 0, tz])          # cv: camera looks +z, object plane facing camera (obj z into face)
M = model_matrix(R, t)
fovy = float(np.degrees(2 * np.arctan(Hc / 2 / f)))
cfg = dict(name=name, fovy=fovy, center=[0, 0, -tz], keyDir=[-0.62, 0.62, 0.48], keyI=3.6, shR=3, envI=0.45, exposure=1.0, moldT=55,
           mats={'prod': dict(color='#c6b096', rough=0.92, env=0.55, ao=1.0)}, pieces=[dict(kind='prod', mat='prod', M=model_matrix(R, t).T.ravel().tolist())])
cfg.update(extra); json.dump(cfg, open(f'r/data/{out}.json', 'w'))
