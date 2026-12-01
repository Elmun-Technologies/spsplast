# Rokki (t63) natija sahnasi uchun: qolip suratidan relyef (normal xarita) + GLB'dagi haqiqiy plitka shakli va terilishi.
# Kirish: media-src/live/t63-qolip.jpg, public/3d/t63/terilgan.glb. Chiqish: $SAHNA_ASSETS/nv/rokki.{json,png}
import cv2, numpy as np, json, os, sys
import trimesh
from shapely.geometry import Polygon
from shapely.ops import unary_union
REPO = sys.argv[1] if len(sys.argv) > 1 else '.'
OUT = os.environ.get('SAHNA_ASSETS', '/tmp/scn') + '/nv/'
R = 0.4                                                     # mm / px
# 1) plitka shakli va terilishi — terilgan.glb dan
s = trimesh.load(f'{REPO}/public/3d/t63/terilgan.glb')
m = s.geometry['t_A']; v, f = m.vertices, m.faces
top = [Polygon(v[t][:, [0, 2]]) for t in f if np.all(v[t][:, 1] > -0.001)]
poly = unary_union([p for p in top if p.area > 1e-9]).simplify(0.0006)
P = np.array(poly.exterior.coords)[:-1]
x0, z0 = P.min(0); x1, z1 = P.max(0)
W, H = int((x1 - x0) * 1000 / R), int((z1 - z0) * 1000 / R)
# 2) qolip tubi (surat): plitka chegarasi bo'yicha kesish (tub chekkalari: x 160..880, y 150..1230 — simmetriya bo'yicha)
g = cv2.imread(f'{REPO}/media-src/live/t63-qolip.jpg', cv2.IMREAD_GRAYSCALE)
c = g[150:1230, 160:880].astype(np.float32)
c = cv2.fastNlMeansDenoising(c.astype(np.uint8), None, 5, 7, 21).astype(np.float32)
c = cv2.flip(c, 1)                                          # quyma — qolipning ko'zgu aksi
c = cv2.resize(c, (W, H), interpolation=cv2.INTER_CUBIC)
hp = c - cv2.GaussianBlur(c, (0, 0), 12)
hp = cv2.GaussianBlur(hp, (0, 0), 0.8); hp /= (hp.std() + 1e-6)
# 3) chekka: plitka konturidan masofa -> silliq hoshiya + faska
mask = np.zeros((H, W), np.uint8)
pts = np.stack([(P[:, 0] - x0) * 1000 / R, (P[:, 1] - z0) * 1000 / R], 1).astype(np.int32)
cv2.fillPoly(mask, [pts], 1)
d = cv2.distanceTransform(mask, cv2.DIST_L2, 5) * R          # mm
h = -hp * 0.22 * np.clip((d - 6) / 3, 0, 1)                 # relyef (mm), chetdan 6 mm ichkarida
h -= np.clip(1 - d / 3.0, 0, 1) * 3.0                       # qirra faskasi
h = cv2.GaussianBlur(h.astype(np.float32), (0, 0), 0.8)
gx = cv2.Sobel(h, cv2.CV_32F, 1, 0, ksize=3) / 8 / R; gy = cv2.Sobel(h, cv2.CV_32F, 0, 1, ksize=3) / 8 / R
n = np.dstack([-gx, gy, np.ones_like(h)]); n /= np.linalg.norm(n, axis=2, keepdims=True)
cv2.imwrite(OUT + 'rokki.png', ((n * 0.5 + 0.5) * 255).clip(0, 255).astype(np.uint8)[..., ::-1])
# 4) JSON: bir xil shakl, 3 rang (mix=1 tasodifiy taqsimlaydi); terilishi GLB dagidek (qator qadami 0.2, siljish 0.1/0.198)
COL = ['#d8d1c3', '#9a958d', '#6b6862']
poly_l = [[round(float(x), 4), round(float(z), 4)] for x, z in P]
json.dump({'types': [{'name': f'R{k}', 'poly': poly_l, 'h': 0.045, 'color': c_, 'n': 'rokki.png'} for k, c_ in enumerate(COL)],
           'a': [0.6, 0], 'b': [0.1, 0.198], 'tiles': [{'t': k, 'x': 0.2 * k, 'z': 0} for k in range(3)]}, open(OUT + 'rokki.json', 'w'))
print('ok', W, H, len(poly_l))
