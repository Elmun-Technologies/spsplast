import numpy as np, cv2, json, subprocess, sys
from PIL import Image
def quad_of(path):
    a = np.asarray(Image.open(path).convert('RGBA')).astype(int)
    m = ((a[..., 3] > 200) & (a[..., 0] > 150) & (a[..., 0] - a[..., 2] > 14)).astype(np.uint8)
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(m); i = 1 + np.argmax(st[1:, 4])
    cs, _ = cv2.findContours((lab == i).astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    hull = cv2.convexHull(max(cs, key=cv2.contourArea))
    for eps in np.linspace(0.002, 0.05, 60):
        ap = cv2.approxPolyDP(hull, eps * cv2.arcLength(hull, True), True)
        if len(ap) <= 4: break
    q = ap.reshape(-1, 2).astype(float)
    # order TL, TR, BR, BL
    s = q.sum(1); d = q[:, 0] - q[:, 1]
    return [q[np.argmin(s)].tolist(), q[np.argmax(d)].tolist(), q[np.argmax(s)].tolist(), q[np.argmin(d)].tolist()], a.shape[1], a.shape[0]
for path, out in [(sys.argv[1], sys.argv[2])]:
    q, W, H = quad_of(path); print(out, q, W, H)
    best = None
    for f in np.linspace(1.2 * W, 6 * W, 40):
        r = subprocess.run(['python3', 'quad_cfg.py', 'fsd016', out, str(W), str(H), json.dumps(q), str(f)], capture_output=True, text=True).stdout
        e = float(r.split()[-1])
        if best is None or e < best[0]: best = (e, f)
    print('best', best)
    subprocess.run(['python3', 'quad_cfg.py', 'fsd016', out, str(W), str(H), json.dumps(q), str(best[1]),
        json.dumps({"tone": "ACESFilmicToneMapping", "keyDir": [-0.45, 0.5, 0.74], "keyI": 3.0, "envI": 0.6, "exposure": 1.25,
                    "mats": {"prod": {"color": "#f2dcbc", "rough": 0.9, "env": 0.7, "ao": 1.0}}})])
    json.dump(q, open(f'r/data/{out}_quad.json', 'w'))
