"""Build render data for a decor: heights (1 mm grid, Float32) + object-space normal map + AO map (0.25 mm) for
product top surface and mold top surface (rim + mirrored cavity).  python3 prep.py fsd008"""
import numpy as np, sys, json, os
from PIL import Image
from scipy.ndimage import zoom, gaussian_filter, map_coordinates
name = sys.argv[1]; RIM = float(sys.argv[2]) if len(sys.argv) > 2 else 45.0
d = np.load(f'hm/{name}.npz'); Z = d['Z'].astype(np.float64); L = float(d['L']); W = float(d['W']); dep = float(d['dep']); ds = float(d['ds'])
B = dep - Z.max()
os.makedirs(f'r/data/{name}', exist_ok=True)

def ao_map(H, ds, R=12.0, dirs=12, steps=10):
    """horizon-based ambient occlusion of a heightfield (mm)."""
    acc = np.zeros_like(H)
    hs = gaussian_filter(H, 1.0)
    for k in range(dirs):
        a = 2 * np.pi * k / dirs; dx, dy = np.cos(a), np.sin(a)
        mx = np.zeros_like(H)
        for s in range(1, steps + 1):
            r = R * (s / steps) ** 1.5
            sh = np.roll(np.roll(hs, int(round(dy * r / ds)), 0), int(round(dx * r / ds)), 1)
            mx = np.maximum(mx, (sh - hs) / r)
        acc += np.sin(np.arctan(np.clip(mx, 0, None)))
    return np.clip(1 - acc / dirs, 0, 1)

def save_surface(tag, H, ds, Lx, Ly, edge_pad):
    # H rows: row 0 = top edge (three +y), cols: x right
    gy, gx = np.gradient(H, ds)            # gy along rows (downwards = -y)
    n = np.stack([-gx, gy, np.ones_like(H)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True)
    Image.fromarray(np.clip((n * 0.5 + 0.5) * 255 + 0.5, 0, 255).astype(np.uint8)).save(f'r/data/{name}/{tag}_n.png')
    ao = ao_map(H, ds)
    Image.fromarray((ao * 255 + 0.5).astype(np.uint8)).save(f'r/data/{name}/{tag}_ao.png')
    g = float(__import__("os").environ.get("GSTEP", "0.5"))   # geometry grid step (mm)
    ny, nx = int(round(Ly / g)) + 1, int(round(Lx / g)) + 1
    yy, xx = np.meshgrid(np.linspace(0, H.shape[0] - 1, ny), np.linspace(0, H.shape[1] - 1, nx), indexing='ij')
    Hs = map_coordinates(gaussian_filter(H, 0.6), [yy, xx], order=1)
    Hs.astype(np.float32).tofile(f'r/data/{name}/{tag}_h.bin')
    return dict(nx=nx, ny=ny, Lx=Lx, Ly=Ly)

# product: top surface z = Z (base top plane z=0, bottom z=-B)
P = save_surface('prod', Z, ds, L, W, 0)
# mold: rim plane z=0, cavity floor z = -(B + Zmirror); 2 mm draft wall with small fillet
rp = int(round(RIM / ds)); Zm = Z[:, ::-1]
Hm = np.zeros((Z.shape[0] + 2 * rp, Z.shape[1] + 2 * rp))
inner = -(B + Zm)
Hm[rp:-rp, rp:-rp] = inner
# draft: distance to the inner boundary limits depth (slope 1:0.08) and soft lip
yy, xx = np.mgrid[0:Hm.shape[0], 0:Hm.shape[1]]
dist = np.minimum.reduce([xx - rp, (Hm.shape[1] - 1 - rp) - xx, yy - rp, (Hm.shape[0] - 1 - rp) - yy]).astype(float) * ds
wall = -np.clip(dist + 0.25, 0, None) / 0.08
Hm = np.maximum(Hm, np.where(dist >= -0.01, wall, 0.0))
Hm = gaussian_filter(Hm, 0.35 / ds * 0.5)
M = save_surface('mold', Hm, ds, L + 2 * RIM, W + 2 * RIM, 0)
# rim mask (1 = flat rim top, 0 = cavity), soft 0.5 mm edge: black PP mold is drawn with a light rim like the catalog renders
from scipy.ndimage import gaussian_filter as gf
rm = gf((Hm > -0.6).astype(float), 0.5 / ds)
Image.fromarray((rm * 255 + 0.5).astype(np.uint8)).resize((Hm.shape[1] // 2, Hm.shape[0] // 2), Image.LANCZOS).save(f'r/data/{name}/mold_rim.png')
json.dump(dict(name=name, L=L, W=W, B=B, dep=dep, rim=RIM, prod=P, mold=M), open(f'r/data/{name}/meta.json', 'w'))
print(name, 'B', round(B, 2), P, M)
