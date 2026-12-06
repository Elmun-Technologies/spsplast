# Skameyka qolip kesmalari -> neytral rang, katalog studiya paneli, sayt uchun oq fonli jpg + alfa niqob
import cv2, numpy as np, os
D = '/home/claude/agent/skw'; os.makedirs(f'{D}/fin', exist_ok=True); os.makedirs(f'{D}/studio', exist_ok=True); os.makedirs(f'{D}/live', exist_ok=True)
WHITE = ('komfort', 'modern', 'klassik')
for n in ('komfort', 'royal', 'panjara', 'modern', 'usimlik', 'klassik'):
    im = cv2.imread(f'{D}/{n}.png', cv2.IMREAD_UNCHANGED); rgb = im[..., :3].astype(np.float32); a = im[..., 3].astype(np.float32) / 255
    m = a > 0.9; g = rgb.mean(2)
    if n in WHITE:
        sel = m & (g > np.percentile(g[m], 50)); wb = rgb[sel].mean(0); rgb = rgb * (wb.mean() / wb)[None, None, :]
        rgb = rgb * (236 / np.percentile(rgb.mean(2)[m], 92))
        bl = cv2.GaussianBlur(rgb, (0, 0), 14); rgb = rgb + (rgb - bl) * 0.35       # relyefni yengil ochish
        lum = rgb.mean(2, keepdims=True); rgb = lum + (rgb - lum) * 0.4             # sariq aks (devor/quyosh) — neytral oq ABS
    else:
        # qora PP: rang tusi (ko'kish/devordan sarg'ish aks) olib tashlanadi — neytral grafit
        lum = rgb.mean(2, keepdims=True); rgb = lum + (rgb - lum) * 0.15
        rgb = rgb * 1.08 + 4
    bl = cv2.GaussianBlur(rgb, (0, 0), 1.4); rgb = np.clip(rgb + (rgb - bl) * 0.5, 0, 255)
    out = np.dstack([rgb.astype(np.uint8), im[..., 3]]); cv2.imwrite(f'{D}/fin/{n}.png', out)
    # studiya paneli (katalog): to'q gradient fon + yumshoq soya, 1600x1500
    OW, OH = 1600, 1500; h, w = out.shape[:2]; sc = min(OW * 0.86 / w, OH * 0.84 / h)
    nw, nh = int(w * sc), int(h * sc); r = cv2.resize(out, (nw, nh), interpolation=cv2.INTER_AREA)
    yy, xx = np.mgrid[0:OH, 0:OW].astype(np.float32)
    d = np.sqrt(((xx - OW * 0.42) / OW) ** 2 + ((yy - OH * 0.38) / OH) ** 2)
    bg = np.clip(78 - 58 * d, 32, 80)[..., None] * np.array([1.0, 1.0, 1.03], np.float32)
    al = np.zeros((OH, OW), np.float32); x0 = (OW - nw) // 2; y0 = (OH - nh) // 2
    al[y0:y0 + nh, x0:x0 + nw] = r[..., 3] / 255
    sh = cv2.GaussianBlur(np.roll(np.roll(al, 22, 0), 10, 1), (0, 0), 18)
    bg = bg * (1 - 0.62 * sh[..., None])
    col = np.zeros((OH, OW, 3), np.float32); col[y0:y0 + nh, x0:x0 + nw] = r[..., :3]
    res = bg * (1 - al[..., None]) + col * al[..., None]
    cv2.imwrite(f'{D}/studio/{n}.jpg', np.clip(res, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 94])
    # sayt: oq fon, 2400 px, 6% hoshiya; niqob — alfa
    S = 2400 / max(h, w); r2 = cv2.resize(out, (int(w * S), int(h * S)), interpolation=cv2.INTER_AREA)
    H2, W2 = r2.shape[:2]; pad = int(max(H2, W2) * 0.06)
    can = np.full((H2 + 2 * pad, W2 + 2 * pad, 3), 255, np.float32); A = r2[..., 3:].astype(np.float32) / 255
    can[pad:pad + H2, pad:pad + W2] = r2[..., :3] * A + 255 * (1 - A)
    msk = np.zeros(can.shape[:2], np.uint8); msk[pad:pad + H2, pad:pad + W2] = r2[..., 3]
    cv2.imwrite(f'{D}/live/{n}-qolip.jpg', can.astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 93]); cv2.imwrite(f'{D}/live/{n}-mask.png', msk)
    print(n, out.shape, can.shape)
