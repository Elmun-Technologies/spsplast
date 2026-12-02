# katalog: o'ng yarimdagi "PANEL" kichik oynasi — quymaning markaziy qismi (900x666)
import cv2, numpy as np, glob, os
for p in sorted(glob.glob('/home/claude/agent/zb/cast/*.png')):
    n = os.path.basename(p)[:-4]
    c = cv2.imread(p, cv2.IMREAD_UNCHANGED)
    if c.shape[2] == 4:
        a = c[..., 3:] / 255.0; c = (c[..., :3] * a + np.array([232, 236, 238]) * (1 - a)).astype(np.uint8)
    h, w = c.shape[:2]; ch = int(h * 0.80); cw = int(ch * 900 / 666); x0 = (w - cw) // 2; y0 = (h - ch) // 2 + (int(h * 0.08) if n == 'milli_arka_qora' else 0)
    cv2.imwrite(f'/home/claude/agent/zb/inset/{n}.jpg', cv2.resize(c[y0:y0 + ch, x0:x0 + cw], (900, 666), interpolation=cv2.INTER_AREA), [cv2.IMWRITE_JPEG_QUALITY, 94])
    print(n)
