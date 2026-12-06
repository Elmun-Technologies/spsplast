import sys, glob, os, numpy as np
from PIL import Image, ImageFilter
from rembg import new_session, remove
s = new_session('isnet-general-use')
jobs = []
for i in range(1, 17):
    n = f'FSD-{i:03d}'
    jobs += [(f'/tmp/zB/Oq_ABS/{n}.jpg', f'{n}-abs'), (f'/tmp/zB/Qora_PP/{n}.jpg', f'{n}-pp')]
for k in (5, 6, 7, 8, 10):
    n = f'KRN-{k:03d}'; jobs.append((f'/tmp/zA/Karniz/{n}.jpg', n))
for src, name in jobs:
    out = f'/home/claude/work/cut/{name}.png'
    if os.path.exists(out): continue
    im = Image.open(src).convert('RGB')
    o = remove(im, session=s, post_process_mask=True)
    a = np.asarray(o).copy()
    al = a[..., 3].astype(float)
    # clean: hard-ish matte, 1px erode via min filter then slight blur
    m = Image.fromarray(a[..., 3]).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(0.8))
    a[..., 3] = np.asarray(m)
    Image.fromarray(a).save(out)
    print(name, flush=True)
