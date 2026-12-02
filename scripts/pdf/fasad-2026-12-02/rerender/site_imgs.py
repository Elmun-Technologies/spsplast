import numpy as np, cv2, json
from PIL import Image
import os; P = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../../public/catalog/2027/'); O = 'site/'
def fit(rgba, size, bbox):
    a = np.asarray(rgba); al = a[..., 3]; ys, xs = np.where(al > 8)
    im = rgba.crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1))
    x0, x1, y0, y1 = bbox; bw, bh = x1 - x0 + 1, y1 - y0 + 1
    s = min(bw / im.width, bh / im.height); im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    c = Image.new('RGBA', (size, size), (0, 0, 0, 0)); c.alpha_composite(im, ((size - im.width) // 2, (size - im.height) // 2)); return c
def bbox_of(path):
    a = np.asarray(Image.open(path)); ys, xs = np.where(a[..., 3] > 10); return xs.min(), xs.max(), ys.min(), ys.max()
def save(im, name, q=90): im.save(O + name, 'WEBP', quality=q, method=6)
# --- FSD-008 ---
n8 = 'fasad_dekor-fsd-008-120x40-dekor-8-'
save(fit(Image.open('v/M008.png'), 1200, bbox_of(P + n8 + 'qolip-3d.webp')), n8 + 'qolip-3d.webp')
save(fit(Image.open('v/W008.png'), 1200, (84, 1115, 84, 1115)), n8 + 'mold-a-3d.webp')
fr = Image.open('v/FR008.png').convert('RGBA')
save(fit(fr, 1200, bbox_of(P + n8 + 'mahsulot-3d.webp')), n8 + 'mahsulot-3d.webp')
t8 = 'tayyor-fsd-008-120x40-dekor-8-tayyor-'
ts = fit(fr, 2000, bbox_of(P + t8 + 'scene.webp')); save(ts, t8 + 'scene.webp')
save(ts.resize((600, 600), Image.LANCZOS), t8 + 'scene-sm.webp')
Image.open('v/S30.jpg').convert('RGB').resize((1400, 858), Image.LANCZOS).save(O + t8 + 'fasad.webp', 'WEBP', quality=92, method=6)
# --- FSD-016 ---
n16 = 'fasad_dekor-fsd-016-50x50-dekor-2-'
save(fit(Image.open('v/M016.png'), 1200, bbox_of(P + n16 + 'qolip-3d.webp')), n16 + 'qolip-3d.webp')
save(fit(Image.open('v/W016.png'), 1200, (84, 1115, 84, 1115)), n16 + 'mold-a-3d.webp')
def angled(orig_path, render_path, quad):
    o = np.asarray(Image.open(orig_path).convert('RGBA')).astype(np.float32)
    r = np.asarray(Image.open(render_path).convert('RGBA')).astype(np.float32)
    q = np.array(quad)
    # erase the old panel (front face + its right/bottom margins); keep hooks and the grey backer on the left
    poly = np.array([q[0] + [2, 2], q[1] + [0, 2], q[1] + [16, 2], q[2] + [16, 30], q[2] + [0, 30], q[3] + [2, 30]], np.int32)
    m = np.zeros(o.shape[:2], np.uint8); cv2.fillPoly(m, [poly], 1)
    cream = ((o[..., 3] > 30) & (o[..., 0] > 140) & (o[..., 0] - o[..., 2] > 14)).astype(np.uint8)
    m = np.maximum(m, cv2.dilate(cream, np.ones((5, 5), np.uint8)))
    o[m > 0, 3] = 0
    a = r[..., 3:] / 255; oa = o[..., 3:] / 255
    outa = a + oa * (1 - a); rgb = (r[..., :3] * a + o[..., :3] * oa * (1 - a)) / np.maximum(outa, 1e-6)
    return Image.fromarray(np.dstack([np.clip(rgb, 0, 255), outa * 255]).astype(np.uint8), 'RGBA')
save(angled(P + n16 + 'mahsulot-3d.webp', 'v/A16m.png', json.load(open('r/data/a16m_quad.json'))), n16 + 'mahsulot-3d.webp')
t16 = 'tayyor-fsd-016-50x50-dekor-2-tayyor-'
ts = angled(P + t16 + 'scene.webp', 'v/A16t.png', json.load(open('r/data/a16t_quad.json'))); save(ts, t16 + 'scene.webp')
save(ts.resize((600, 600), Image.LANCZOS), t16 + 'scene-sm.webp')
Image.open('v/S38.jpg').convert('RGB').resize((1400, 858), Image.LANCZOS).save(O + t16 + 'fasad.webp', 'WEBP', quality=92, method=6)
print('ok')
