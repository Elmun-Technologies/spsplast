# PL-004 site images (run from the working dir: v/sW.png sB.png sP.png M47.png R04.jpg S47.jpg).  Writes into public/catalog/2027/ + public/3d/pl-004/r_04.jpg
import numpy as np, shutil, os
from PIL import Image
from site_imgs_lib import fit, bbox_of, P
def save(im, name, q=90): im.save(P + name, 'WEBP', quality=q, method=6)
n = 'fasad_dekor-pl-004-40x120-riflyoniy-'; t = 'tayyor-pl-004-40x120-riflyoniy-tayyor-'
def crop(im): a = np.asarray(im); ys, xs = np.where(a[..., 3] > 8); return im.crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1))
W, B, Pr = (crop(Image.open(f'v/{k}.png').convert('RGBA')) for k in ('sW', 'sB', 'sP'))
save(fit(Image.open('v/sW.png').convert('RGBA'), 1200, (84, 1115, 84, 1115)), n + 'mold-a-3d.webp')
duo = Image.new('RGBA', (int(B.width * 1.0 + W.width * 0.95), max(B.height, W.height)), (0, 0, 0, 0))
duo.alpha_composite(B, (0, 0)); duo.alpha_composite(W, (int(B.width * 0.95), (duo.height - W.height)))
save(fit(duo, 1200, bbox_of(P + n + 'qolip-3d.webp')), n + 'qolip-3d.webp')
save(fit(Image.open('v/M47.png').convert('RGBA'), 1200, bbox_of(P + n + 'qolip.webp')), n + 'qolip.webp')
save(fit(Pr, 1200, bbox_of(P + n + 'mahsulot-3d.webp')), n + 'mahsulot-3d.webp')
ts = fit(Pr, 1520, bbox_of(P + t + 'scene.webp')); save(ts, t + 'scene.webp'); save(ts.resize((600, 600), Image.LANCZOS), t + 'scene-sm.webp')
s = Image.open('v/R04.jpg').convert('RGB'); s.save(P + n + 'scene-3d.webp', 'WEBP', quality=92, method=6)
s.resize((720, 540), Image.LANCZOS).save(P + n + 'scene-sm-3d.webp', 'WEBP', quality=90, method=6)
Image.open('v/S47.jpg').convert('RGB').resize((1400, 2012), Image.LANCZOS).save(P + t + 'fasad.webp', 'WEBP', quality=92, method=6)
shutil.copy('v/R04.jpg', os.path.join(P, '../../3d/pl-004/r_04.jpg'))
print('ok')
