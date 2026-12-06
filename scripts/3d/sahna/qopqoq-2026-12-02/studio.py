# Qolip renderi (RGBA, ustdan) -> katalog studiya kartochkasi (to'q fon, soya, burilgan) — scripts/3d/yevrozabor-2026-12-01/studio.py bilan bir xil fon.
# python3 studio.py <rgba.png> <out.jpg> [burchak=-24] [kenglik=1600] [balandlik=1500] [to'ldirish=0.94]
import cv2, numpy as np, sys
src, out = sys.argv[1], sys.argv[2]; ang = float(sys.argv[3]) if len(sys.argv) > 3 else -24
OW = int(sys.argv[4]) if len(sys.argv) > 4 else 1600; OH = int(sys.argv[5]) if len(sys.argv) > 5 else 1500
FILL = float(sys.argv[6]) if len(sys.argv) > 6 else 0.94
im = cv2.imread(src, cv2.IMREAD_UNCHANGED)
ys, xs = np.where(im[..., 3] > 8); im = im[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
h, w = im.shape[:2]; S = 3; CW, CH = OW * S, OH * S
th = np.deg2rad(abs(ang)); sc = min((CW * FILL) / (w * np.cos(th) + h * np.sin(th)), (CH * FILL * 0.85) / (w * np.sin(th) + h * np.cos(th)))
M = cv2.getRotationMatrix2D((w / 2, h / 2), ang, sc); M[0, 2] += CW / 2 - w / 2; M[1, 2] += CH / 2 - h / 2
prem = im.astype(np.float32); prem[..., :3] *= prem[..., 3:] / 255
wr = cv2.warpAffine(prem, M, (CW, CH), flags=cv2.INTER_AREA if sc < 1 else cv2.INTER_LANCZOS4)
al = np.clip(wr[..., 3] / 255, 0, 1); rgb = wr[..., :3]
yy, xx = np.mgrid[0:CH, 0:CW].astype(np.float32)
d = np.sqrt(((xx - CW * 0.42) / CW) ** 2 + ((yy - CH * 0.38) / CH) ** 2)
bg = np.clip(78 - 58 * d, 32, 80)[..., None] * np.array([1.0, 1.0, 1.03], np.float32)
sh = cv2.GaussianBlur(np.roll(np.roll(al, 28 * S, 0), 10 * S, 1), (0, 0), 26 * S / 3 * 2)
bg = bg * (1 - 0.62 * sh[..., None])
res = rgb + bg * (1 - al[..., None])
cv2.imwrite(out, cv2.resize(np.clip(res, 0, 255).astype(np.uint8), (OW, OH), interpolation=cv2.INTER_AREA), [cv2.IMWRITE_JPEG_QUALITY, 94])
