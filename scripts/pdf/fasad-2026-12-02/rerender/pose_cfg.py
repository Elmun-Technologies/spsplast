"""Piece (mould or product) posed by yaw/pitch/roll (deg) from the frontal view and fitted into a Wc x Hc canvas
(near-orthographic, f=6000).  usage: pose_cfg.py <name> <out> mold|prod <Wc> <Hc> <yaw> <pitch> <roll> <fill> ['<extra json>']
roll = in-plane turn first (90 = long side vertical); yaw = turn about the vertical image axis, pitch = about the horizontal one."""
import json, sys, numpy as np, cv2
from cfg import model_matrix
name, out, kind, Wc, Hc = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]), int(sys.argv[5])
yaw, pitch, roll, fill = (float(v) for v in sys.argv[6:10])
extra = json.loads(sys.argv[10]) if len(sys.argv) > 10 else {}
meta = json.load(open(f'r/data/{name}/meta.json'))
L, W = (meta['L'] + 2 * meta['rim'], meta['W'] + 2 * meta['rim']) if kind == 'mold' else (meta['L'], meta['W'])
f = 6000.0
rv = lambda a, v: cv2.Rodrigues(np.radians(a) * np.array(v, float))[0]
R = rv(pitch, [1, 0, 0]) @ rv(yaw, [0, 1, 0]) @ rv(roll, [0, 0, 1])
H = 30.0 if kind == 'mold' else 40.0
box = np.array([[x, y, z] for x in (-L/2, L/2) for y in (-W/2, W/2) for z in (0, H)], float)
def proj(tz):
    P = (R @ box.T).T + [0, 0, tz]; return f * P[:, :2] / P[:, 2:3]
tz = f * 20.0
for _ in range(6):
    p = proj(tz); ext = p.max(0) - p.min(0); tz *= max(ext[0] / (fill * Wc), ext[1] / (fill * Hc))
p = proj(tz); c = (p.max(0) + p.min(0)) / 2
t = np.array([-c[0] * tz / f, -c[1] * tz / f, tz]) + 0
# recentre exactly: shift so the projected centre lands on the principal point
t[:2] -= 0
cfgM = model_matrix(R, t)
fovy = float(np.degrees(2 * np.arctan(Hc / 2 / f)))
mats = {'black': dict(color='#111112', rough=0.2, clear=0.6, clearR=0.12, env=1.6, ao=1.0, rimColor='#b8b8b8', rimRough=0.45, sideColor='#9a9a9a'),
        'white': dict(color='#e2e2df', rough=0.42, env=0.9, ao=1.0),
        'prod': dict(color='#f0cfa4', rough=0.92, env=0.55, ao=1.0)}
mat = extra.pop('mat', 'prod' if kind == 'prod' else 'white')
cen = (np.diag([1, -1, -1.]) @ t).tolist()
cfg = dict(name=name, fovy=fovy, center=cen, keyDir=[-0.6, 0.7, 0.5], keyI=3.8, shR=4, envI=0.45, exposure=1.0, moldT=55,
           tone='ACESFilmicToneMapping', mats={mat: mats[mat]}, pieces=[dict(kind=kind, mat=mat, M=cfgM.T.ravel().tolist())])
for k, v in extra.items():
    if k == 'mats': cfg['mats'][mat].update(v.get(mat, {}))
    else: cfg[k] = v
json.dump(cfg, open(f'r/data/{out}.json', 'w')); print(out, 'tz', round(tz), 'ext', (p.max(0) - p.min(0)).round())
