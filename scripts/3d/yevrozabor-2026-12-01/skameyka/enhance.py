# Skameyka qolip kesmalari: relyefni aniq ko'rsatish (2026-12-08). Xom kesma <n>.png -> v2/<n>.png
# Usul: past chastotali yorug'lik tekislanadi (oq qolip — toza oq, qora — grafit), relyef (nisbat f/low) kuchaytiriladi;
# suv tomchisi/chang nuqtalari inpaint. AI yo'q — faqat yorug'lik/kontrast.
import cv2, numpy as np
WHITE = ('komfort', 'modern', 'klassik')
def specks(u8, a, dark=True):
    g = cv2.cvtColor(u8, cv2.COLOR_BGR2GRAY); img = (255 - g) if dark else g
    th = cv2.morphologyEx(img, cv2.MORPH_TOPHAT, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (13, 13)))
    b = ((th > (28 if dark else 34)) & (a > 0.95)).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(b, 8)
    ok = (st[:, 4] <= 120) & (st[:, 2] <= 15) & (st[:, 3] <= 15) & (st[:, 4] >= 0.25 * st[:, 2] * st[:, 3]); ok[0] = False
    m = cv2.dilate(ok[lab].astype(np.uint8) * 255, np.ones((3, 3), np.uint8))
    return cv2.inpaint(u8, m, 3, cv2.INPAINT_TELEA), int(ok.sum())
def mblur(f, m, s):
    return cv2.GaussianBlur(f * m, (0, 0), s) / np.maximum(cv2.GaussianBlur(m, (0, 0), s), 1e-3)
P = {  # n: (low sigma, target level, relief gamma, fine sharpen)
 'white': (40, 236, 1.9, 0.45), 'black': (40, 62, 1.35, 0.35)}
def enhance(n, im):
    rgb = im[..., :3].astype(np.float32); a = im[..., 3].astype(np.float32) / 255; m = (a > 0.5).astype(np.float32)
    lum = rgb.mean(2, keepdims=True); rgb = lum + (rgb - lum) * (0.25 if n in WHITE else 0.1)   # neytral rang
    u8, k = specks(np.clip(rgb, 0, 255).astype(np.uint8), a, n in WHITE)
    if n not in WHITE: u8 = cv2.fastNlMeansDenoisingColored(u8, None, 4, 4, 7, 21)
    f = u8.astype(np.float32).mean(2) + 1
    s, T, g, sh = P['white' if n in WHITE else 'black']
    low = mblur(f, m, s)
    r = f / np.maximum(low, 1)
    out = T * np.power(np.clip(r, 0.05, 4), g)
    if n in WHITE: out = 255 - (255 - out) * 1.0
    out = out + (out - cv2.GaussianBlur(out, (0, 0), 1.4)) * sh
    out = np.clip(out, 0, 255)
    tint = np.array([1.0, 1.0, 1.0], np.float32) if n in WHITE else np.array([1.03, 1.0, 0.98], np.float32)  # BGR
    res = np.clip(out[..., None] * tint, 0, 255).astype(np.uint8)
    return np.dstack([res, im[..., 3]]), k
if __name__ == '__main__':
    import sys
    for n in sys.argv[1:]:
        im = cv2.imread(f'/home/claude/agent/skw/{n}.png', cv2.IMREAD_UNCHANGED)
        out, k = enhance(n, im); cv2.imwrite(f'/home/claude/agent/skw/v2/{n}.png', out); print(n, 'specks', k)
