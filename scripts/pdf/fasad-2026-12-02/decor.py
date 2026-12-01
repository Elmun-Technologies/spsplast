# Decor mold panels: owner's rectified phone photo on the catalog's dark studio square (no AI, only crop/perspective/WB).
import numpy as np
from PIL import Image, ImageFilter, ImageDraw
SQ = (206, 516, 2313, 2520)            # x0, y0, x1, y1 of the dark square in the 2520x3552 left raster
COEF = np.array([75.49, -4.85, 3.4, -34.94, -29.4, 6.96])
def background():
    x0, y0, x1, y1 = SQ; W, H = x1 - x0, y1 - y0
    yy, xx = np.mgrid[0:H, 0:W]; X = xx / W - 0.5; Y = yy / H - 0.5
    v = COEF[0] + COEF[1] * X + COEF[2] * Y + COEF[3] * X * X + COEF[4] * Y * Y + COEF[5] * X * Y
    v = v + np.random.default_rng(7).normal(0, 0.6, v.shape)        # dither against banding
    return np.repeat(np.clip(v, 0, 255)[:, :, None], 3, 2)
def prep(path, wb, inset=0.006):
    im = Image.open(path).convert('RGB'); w, h = im.size
    dx, dy = int(w * inset), int(h * inset * w / h if h < w else h * inset)
    im = im.crop((dx, dy, w - dx, h - dy))
    a = np.asarray(im).astype(float)
    if wb:
        c = a[a.shape[0] // 4: 3 * a.shape[0] // 4, a.shape[1] // 4: 3 * a.shape[1] // 4].reshape(-1, 3)
        m = c.mean(0); g = m.mean()
        a = a * (g / m)                                             # gray-world: remove the blue cast of the room light
        a = np.clip(a * (228 / np.percentile(a, 97)), 0, 255)
    return Image.fromarray(a.astype(np.uint8))
def compose(raster, mold_path, frac_w, wb, frac_h=None):
    x0, y0, x1, y1 = SQ; W, H = x1 - x0, y1 - y0
    bg = background()
    m = prep(mold_path, wb)
    tw = int(W * frac_w); th = int(tw * m.height / m.width)
    if frac_h and th > H * frac_h:
        th = int(H * frac_h); tw = int(th * m.width / m.height)
    m = m.resize((tw, th), Image.LANCZOS)
    r = max(6, tw // 160)
    mask = Image.new('L', (tw, th), 0); ImageDraw.Draw(mask).rounded_rectangle((0, 0, tw - 1, th - 1), r, fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(1.2))
    px, py = (W - tw) // 2, (H - th) // 2
    sh = Image.new('L', (W, H), 0); sh.paste(mask, (px + 22, py + 34))
    sh = np.asarray(sh.filter(ImageFilter.GaussianBlur(34))).astype(float) / 255 * 0.62
    out = bg * (1 - sh[:, :, None])
    big = np.zeros((H, W, 3)); big[py:py + th, px:px + tw] = np.asarray(m)
    al = np.zeros((H, W)); al[py:py + th, px:px + tw] = np.asarray(mask) / 255
    out = out * (1 - al[:, :, None]) + big * al[:, :, None]
    ras = np.asarray(raster.convert('RGB')).copy()
    ras[y0:y1, x0:x1] = np.clip(out, 0, 255).astype(np.uint8)
    return Image.fromarray(ras)
