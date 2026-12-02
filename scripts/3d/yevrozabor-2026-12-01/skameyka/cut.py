# Skameyka qolipi: DSC surat -> fonsiz kesma (rembg isnet-general-use), to'liq aniqlikda niqob
import cv2, numpy as np, sys
from rembg import remove, new_session
S = new_session('isnet-general-use')
JOBS = {  # name: (dsc, x-range fraction (for pairs), out)
 'komfort': (142, (0, 1)), 'royal': (141, (0, 1)), 'panjara': (143, (0, 1)), 'modern': (144, (0, 1)),
 'usimlik': (152, (0, 0.52)), 'klassik': (152, (0.48, 1)),
}
only = sys.argv[1:]
for n, (d, (f0, f1)) in JOBS.items():
    if only and n not in only: continue
    im = cv2.imread(f'/home/claude/agent/dsc/DSC{d:05d}.JPG')   # EXIF bo'yicha buriladi
    H, W = im.shape[:2]
    x0, x1 = int(W * f0), int(W * f1); sub = im[:, x0:x1]
    s = 1800 / max(sub.shape[:2]); sm = cv2.resize(sub, None, fx=s, fy=s, interpolation=cv2.INTER_AREA)
    m = remove(sm, session=S, only_mask=True)
    m = np.array(m) if not isinstance(m, np.ndarray) else m
    # orqadagi yog'och (to'q sariq, to'yingan) niqobdan chiqariladi
    hsv = cv2.cvtColor(sm, cv2.COLOR_BGR2HSV)
    wood = (hsv[..., 0] >= 5) & (hsv[..., 0] <= 30) & (hsv[..., 1] > 85) & (hsv[..., 2] > 80)
    wood = cv2.dilate(wood.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0
    m = np.where(wood, 0, m).astype(np.uint8)
    if n in ('royal', 'panjara', 'usimlik'):   # qora qolip: oq devor/fon bo'laklari chiqariladi
        bright = ((hsv[..., 2] > 150) & (hsv[..., 1] < 70)) | ((hsv[..., 0] >= 5) & (hsv[..., 0] <= 30) & (hsv[..., 1] > 40) & (hsv[..., 2] > 70))
        m = np.where(bright, 0, m).astype(np.uint8)
    # yaxlit niqob: yarim shaffof dog'lar (aks) to'ldiriladi
    m = np.where(m > 60, 255, 0).astype(np.uint8)
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9)))
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5)))
    # eng katta komponent
    b = (m > 127).astype(np.uint8); nlab, lab, st, _ = cv2.connectedComponentsWithStats(b, 8)
    k = 1 + int(np.argmax(st[1:, 4])); keep = (lab == k)
    keep = cv2.morphologyEx(keep.astype(np.uint8), cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15))) > 0
    m = np.where(keep, m, 0).astype(np.uint8)
    # teshiklarni to'ldirish (ichki fon emas — qolip yaxlit)
    ff = (m > 127).astype(np.uint8) * 255; h2, w2 = ff.shape; fl = ff.copy(); mm = np.zeros((h2 + 2, w2 + 2), np.uint8)
    cv2.floodFill(fl, mm, (0, 0), 255); holes = cv2.bitwise_not(fl); m = np.maximum(m, holes)
    M = cv2.resize(m, (sub.shape[1], sub.shape[0]), interpolation=cv2.INTER_CUBIC)
    M = cv2.GaussianBlur(M, (0, 0), 1.2)
    ys, xs = np.where(M > 20); pad = 40
    y0, y1, xa, xb = max(0, ys.min() - pad), min(H, ys.max() + pad), max(0, xs.min() - pad), min(sub.shape[1], xs.max() + pad)
    rgba = np.dstack([sub[y0:y1, xa:xb], M[y0:y1, xa:xb]])
    cv2.imwrite(f'{n}.png', rgba); print(n, rgba.shape)
