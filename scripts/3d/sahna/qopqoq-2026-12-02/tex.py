# G'isht teksturasi (protsedura): $SAHNA_ASSETS/tex/brick_a.png (rang) + brick_n.png (normal). Tayl 1.0 × 0.975 m:
# 250×65 mm g'isht, 10 mm chok, 4 × 13 qator, yarim g'ishtga siljigan terim.
import numpy as np, cv2, os
from scipy.ndimage import gaussian_filter
OUT = os.environ.get('SAHNA_ASSETS', '/tmp/scn') + '/tex'
R = np.random.default_rng(7)
W, H = 2048, 1997                      # 2.048 px/mm
mm = W / 1000.0
BW, BH, J = 250, 65, 10
y, x = np.mgrid[0:H, 0:W] / mm
row = np.floor(y / (BH + J)).astype(int)
xs = x + np.where(row % 2 == 1, (BW + J) / 2, 0)
col = np.floor(xs / (BW + J)).astype(int) % 4
fx = xs % (BW + J); fy = y % (BH + J)
# chokgacha masofa (mm)
d = np.minimum.reduce([fx - J / 2, BW + J / 2 - fx, fy - J / 2, BH + J / 2 - fy])
def noise(s, a=1.0): return gaussian_filter(R.standard_normal((H, W)), s * mm, mode='wrap') * a
n1 = noise(0.4); n2 = noise(3); n3 = noise(25)
n1 /= n1.std(); n2 /= n2.std(); n3 /= n3.std()
# g'isht chetlari notekis (sinish), choklar ichkarida
edge = d + 0.45 * n2 + 0.3 * n1
brick = edge > 0
idx = (row * 7 + col * 13) % 97
rb = np.random.default_rng(3).random((200, 4))
base = np.array([0.70, 0.43, 0.32])   # pishiq g'isht (to'q-sariq qizil)
tone = 0.86 + 0.24 * rb[idx, 0]; warm = rb[idx, 1] - 0.5; burnt = rb[idx, 2] > 0.90
c = np.dstack([base[0] * tone * (1 + 0.10 * warm), base[1] * tone * (1 - 0.05 * warm), base[2] * tone * (1 - 0.14 * warm)])
c = np.where(burnt[..., None], c * np.array([0.74, 0.68, 0.68]), c)
c *= (1 + 0.06 * n2[..., None] + 0.035 * n1[..., None] + 0.05 * n3[..., None])
# qora/och dog'lar (pishirish izlari)
sp = (noise(1.2) > 2.3)[..., None]; c = np.where(sp, c * 0.72, c)
mortar = np.ones((H, W, 3)) * np.array([0.66, 0.64, 0.60]) * (1 + 0.07 * n1[..., None] + 0.05 * n2[..., None])
alb = np.where(brick[..., None], c, mortar)
# balandlik: g'isht yuzi 0, chok -4 mm; chetlari yumaloq
hgt = np.where(brick, 0.0, -4.0) + np.where(brick, 0.25 * n2 + 0.12 * n1, 0.3 * n1)
hgt = gaussian_filter(hgt, 0.6 * mm, mode='wrap')
gy, gx = np.gradient(hgt, 1 / mm)
nrm = np.dstack([-gx, gy, np.ones_like(hgt) * 1.0]); nrm /= np.linalg.norm(nrm, axis=2, keepdims=True)
cv2.imwrite(f'{OUT}/brick_a.png', (np.clip(alb, 0, 1) ** (1 / 1.0) * 255)[..., ::-1].astype(np.uint8))
cv2.imwrite(f'{OUT}/brick_n.png', ((nrm * 0.5 + 0.5) * 255)[..., ::-1].astype(np.uint8))
print('ok')
