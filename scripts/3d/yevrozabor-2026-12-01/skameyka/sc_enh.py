# Skameyka natija suratlari (sc/): oq beton yon devordagi naqsh aniqroq (faqat yorug'/rangsiz joylarda lokal kontrast),
# beton ustidagi mayda qora nuqtalar (chang) tekis joyda tozalanadi. Panjara sahnasi (o'zi tiniq) qayta ishlanmaydi. Kompozitsiya, rang, fon o'zgarmaydi. 2026-12-08.
import cv2, numpy as np, sys
def run(src, dst):
    im = cv2.imread(src); f = im.astype(np.float32)
    hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV).astype(np.float32)
    conc = ((hsv[..., 2] > 150) & (hsv[..., 1] < 40)).astype(np.float32)
    conc = cv2.morphologyEx(conc, cv2.MORPH_OPEN, np.ones((9, 9), np.uint8))
    conc = cv2.GaussianBlur(conc, (0, 0), 6)
    # chang nuqtalari (faqat betonda)
    g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
    th = cv2.morphologyEx(255 - g, cv2.MORPH_TOPHAT, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (11, 11)))
    b = ((th > 30) & (conc > 0.8)).astype(np.uint8); n, lab, st, _ = cv2.connectedComponentsWithStats(b, 8)
    ok = (st[:, 4] <= 40) & (st[:, 2] <= 8) & (st[:, 3] <= 8); ok[0] = False
    flat = cv2.GaussianBlur(np.abs(cv2.Laplacian(g.astype(np.float32), cv2.CV_32F)), (0, 0), 9) < 6   # faqat tekis betonda
    ok &= np.array([True] + [bool(flat[lab == i].mean() > 0.9) if ok[i] else False for i in range(1, n)])
    mk = cv2.dilate(ok[lab].astype(np.uint8) * 255, np.ones((3, 3), np.uint8))
    f = cv2.inpaint(im, mk, 3, cv2.INPAINT_TELEA).astype(np.float32)
    L = f.mean(2, keepdims=True)
    det = L - cv2.GaussianBlur(L, (0, 0), 10)[..., None]
    fine = L - cv2.GaussianBlur(L, (0, 0), 2)[..., None]
    f = f + (det * 1.1 + fine * 0.5) * conc[..., None]
    cv2.imwrite(dst, np.clip(f, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 94]); return int(ok.sum())
if __name__ == '__main__':
    for n in sys.argv[1:]: print(n, run(f'/tmp/zc/sc_old/{n}.jpg', f'/home/claude/agent/skw/sc/{n}.jpg'))
