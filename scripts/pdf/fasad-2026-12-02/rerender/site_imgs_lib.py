import numpy as np, cv2, json
from PIL import Image
import os; P = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../../public/catalog/2027/')
def fit(rgba, size, bbox):
    a = np.asarray(rgba); al = a[..., 3]; ys, xs = np.where(al > 8)
    im = rgba.crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1))
    x0, x1, y0, y1 = bbox; bw, bh = x1 - x0 + 1, y1 - y0 + 1
    s = min(bw / im.width, bh / im.height); im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    c = Image.new('RGBA', (size, size), (0, 0, 0, 0)); c.alpha_composite(im, ((size - im.width) // 2, (size - im.height) // 2)); return c
def bbox_of(path):
    a = np.asarray(Image.open(path)); ys, xs = np.where(a[..., 3] > 10); return xs.min(), xs.max(), ys.min(), ys.max()
def save(im, name, q=90): im.save(O + name, 'WEBP', quality=q, method=6)
