# Quyma (cast/) -> three.js teksturalari: albedo (_a, 3000 px) + normal xarita (_n) yorug'lik relyefidan.
import cv2, numpy as np, sys, os
T = '/tmp/scn/tex'
for n in sys.argv[1:]:
    c = cv2.imread(f'/home/claude/agent/zb/cast/{n}.png', cv2.IMREAD_UNCHANGED)
    W = 3000; H = int(round(W * c.shape[0] / c.shape[1]))
    c = cv2.resize(c, (W, H), interpolation=cv2.INTER_AREA)
    cv2.imwrite(f'{T}/zb_{n}_a.png', c)
    L = c[..., :3].mean(2).astype(np.float32) / 255
    h = cv2.GaussianBlur(L, (0, 0), 2) - cv2.GaussianBlur(L, (0, 0), 30)
    k = 2.6 if n.endswith('_qora') else 4.0
    gx = cv2.Sobel(h, cv2.CV_32F, 1, 0, ksize=3); gy = cv2.Sobel(h, cv2.CV_32F, 0, 1, ksize=3)
    nv = np.dstack([-k * gx, k * gy, np.ones_like(h)]); nv /= np.linalg.norm(nv, axis=2, keepdims=True)
    enc = ((nv + 1) * 127.5).clip(0, 255).astype(np.uint8)
    cv2.imwrite(f'{T}/zb_{n}_n.png', enc[..., ::-1])   # RGB=xyz -> BGR fayl
    print(n, W, H, 'nx std', round(float(nv[..., 0].std()), 3))
