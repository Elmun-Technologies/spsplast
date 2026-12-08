# Egasining K-suratlari (Tyaga_va_karnizlar_26.zip, pushti-bej fon) -> fonsiz kesma (rang kaliti R-G + eng katta bo'lak, teshik to'ldiriladi)
import sys, numpy as np, cv2
from PIL import Image
SRC = '/home/claude/agent/tyaga26'; DST = '/home/claude/work/cut4'
for n in sys.argv[1:]:
    im = cv2.imread(f'{SRC}/{n}.jpg'); f = im.astype(np.float32); b, g, r = f[..., 0], f[..., 1], f[..., 2]
    L = f.mean(2)
    # fon: R-G ~ 15-25 (pushti), qolip: R-G < 9 (oq/krem: R-G ~3-7) yoki juda yorug'
    key = ((r - g) < 10.5) | (L > 228) | ((r - b) < 12)
    if n == 'K35': key = (L < 95) | (((r - g) < 6) & (L < 150))
    m = key.astype(np.uint8)
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((7, 7), np.uint8))
    k, lab, st, _ = cv2.connectedComponentsWithStats(m, 8); i = 1 + int(np.argmax(st[1:, 4])); m = (lab == i).astype(np.uint8)
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (21, 21)))
    ff = m * 255; h, w = m.shape; fl = ff.copy(); mm = np.zeros((h + 2, w + 2), np.uint8); cv2.floodFill(fl, mm, (0, 0), 255)
    m = np.maximum(ff, cv2.bitwise_not(fl))
    m = cv2.erode(m, np.ones((3, 3), np.uint8)); a = cv2.GaussianBlur(m, (0, 0), 1.0)
    rgba = np.dstack([im[..., ::-1], a]); Image.fromarray(rgba).save(f'{DST}/{n}.png'); print(n, round(m.mean() / 255, 3))
