import cv2, numpy as np, sys
# qolip surati (r3: to'g'rilangan, soya tasmasi olingan, tabiiy oq) -> beton quyma ko'rinishi
# qolip bo'shlig'i (L,T,R,B) r3 koordinatalarida, qo'lda tekshirilgan (yuqori/past chetdagi gardish kirmaydi)
CROP = {
 'kamen_mozaika_oq': (66, 140, 3934, 1046), 'koltsa_past_oq': (45, 100, 3942, 1066),
 'milli_labirint_oq': (58, 132, 3938, 1048), 'milli_orta_oq': (66, 138, 3939, 1044),
 'naqsh_tor_oq': (66, 52, 3917, 1044), 'plitnyak_oq': (67, 67, 3962, 1064),
 'qoya_tosh_oq': (70, 42, 3945, 1075), 'reyka_oq': (53, 38, 3947, 1057),
}
name = sys.argv[1]; out = sys.argv[2]; K = float(sys.argv[3]) if len(sys.argv) > 3 else 2.0
L, T, R, B = CROP[name]
im = cv2.imread(f'/home/claude/agent/zb/r3/{name}.png')
m = 8
im = im[T + m:B - m, L + m:R - m]
im = cv2.flip(im, 0)          # quyma — qolipning teskari tomoni (panel tekislikda buriladi)
g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY).astype(np.float32) / 255
base = cv2.GaussianBlur(g, (0, 0), 80)
sh = g / np.maximum(base, 1e-3)
sh = np.clip(1 + (sh - 1) * K, 0.35, 1.5)
rng = np.random.default_rng(1)
h, w = g.shape
noise = cv2.GaussianBlur(rng.normal(0, 1, (h, w)).astype(np.float32), (0, 0), 1.1) * 0.035
blot = cv2.resize(cv2.GaussianBlur(rng.normal(0, 1, (h // 8, w // 8)).astype(np.float32), (0, 0), 6), (w, h)) * 0.05
pores = cv2.GaussianBlur((rng.random((h, w)) < 0.0016).astype(np.float32), (0, 0), 1.3) * -2.5
tone = np.array([168, 174, 178], np.float32) / 255  # BGR beton
lum = sh * (1 + noise + blot) + pores * 0.5
res = np.clip(lum[..., None] * tone[None, None, :] * 1.05, 0, 1)
res = cv2.resize((res * 255).astype(np.uint8), (3800, 1000), interpolation=cv2.INTER_LANCZOS4)
cv2.imwrite(out, res); print(name, (L, T, R, B))
