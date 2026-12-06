# Render natijalarini sayt va katalog fayllariga aylantiradi (bir martalik; kirish: $CAPS/out/*.png|jpg).
#  sayt:   media-src/live/<slug>-{qolip,plitka,sahna}.jpg + media-src/clean/zabor-<slug>-{mold,tile}-a.png ("kompozitsiya alfa", sha bilan)
#  katalog: $CAPS/cat/{studio,inset,sc}/<kalit>.jpg  (scripts/pdf/yevrozabor-2026-12-01.py o'qiydi)
import cv2, numpy as np, json, hashlib, os, subprocess, sys
os.chdir('/home/claude/spsplast'); C = os.environ.get('CAPS', '/home/claude/agent/caps'); O = f'{C}/out'
ITEMS = [('soty-ustun-qopqogi', 'soty_pir', 'mold_pir', 'cast_pir', 'sc_pir'), ('soty-ikki-qiyali-qopqoq', 'soty_gab', 'mold_gab', 'cast_gab', 'sc_gab')]
man = json.load(open('media-src/clean/manifest.json'))
sha = lambda p: hashlib.sha1(open(p, 'rb').read()).hexdigest()[:16]
def trim(im, pad=0.0):
    ys, xs = np.where(im[..., 3] > 8); im = im[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    if pad:
        p = int(max(im.shape[:2]) * pad); im = cv2.copyMakeBorder(im, p, p, p, p, cv2.BORDER_CONSTANT, value=(0, 0, 0, 0))
    return im
def on(im, bg):  # RGBA -> RGB (alfa bo'yicha)
    a = im[..., 3:].astype(np.float32) / 255; return np.clip(im[..., :3] * a + np.array(bg, np.float32) * (1 - a), 0, 255).astype(np.uint8)
for slug, k, mold, cast, scn in ITEMS:
    for kind, name, src in (('mold', 'qolip', mold), ('tile', 'plitka', cast)):
        im = trim(cv2.imread(f'{O}/{src}.png', cv2.IMREAD_UNCHANGED), 0.06)
        if im.shape[1] > 1500: im = cv2.resize(im, (1500, int(im.shape[0] * 1500 / im.shape[1])), interpolation=cv2.INTER_AREA)
        jpg = f'media-src/live/{slug}-{name}.jpg'; cv2.imwrite(jpg, on(im, (255, 255, 255)), [cv2.IMWRITE_JPEG_QUALITY, 94])
        dst = f'zabor-{slug}-{kind}-a'; cv2.imwrite(f'media-src/clean/{dst}.png', im[..., 3])
        man[dst] = {"src": jpg, "status": "ok", "method": "kompozitsiya alfa", "cover": 0.0, "edge": 0.0,
                    "note": "2026-12-02: egasining suratidan o'lchangan naqshdan 3D render (scripts/3d/sahna/qopqoq-2026-12-02); alfa = render alfa kanali; images:bg qayta yasamasin", "sha": sha(jpg)}
    if os.path.exists(f'{O}/{scn}.jpg'):
        cv2.imwrite(f'media-src/live/{slug}-sahna.jpg', cv2.imread(f'{O}/{scn}.jpg'), [cv2.IMWRITE_JPEG_QUALITY, 93])
    # katalog
    for d in ('studio', 'inset', 'sc'): os.makedirs(f'{C}/cat/{d}', exist_ok=True)
    subprocess.run(['python3', 'scripts/3d/sahna/qopqoq-2026-12-02/studio.py', f'{O}/{mold}.png', f'{C}/cat/studio/{k}.jpg', '-24'], check=True)
    c = trim(cv2.imread(f'{O}/{cast}.png', cv2.IMREAD_UNCHANGED), 0.0); h, w = c.shape[:2]
    cw = int(max(w, h * 900 / 666) * 1.1); ch = int(cw * 666 / 900); can = np.zeros((ch, cw, 4), np.uint8); y0 = (ch - h) // 2; x0 = (cw - w) // 2
    can[y0:y0 + h, x0:x0 + w] = c; cv2.imwrite(f'{C}/cat/inset/{k}.jpg', cv2.resize(on(can, (232, 236, 238)), (900, 666), interpolation=cv2.INTER_AREA), [cv2.IMWRITE_JPEG_QUALITY, 94])
    if os.path.exists(f'{O}/{scn}.jpg'): cv2.imwrite(f'{C}/cat/sc/{k}.jpg', cv2.imread(f'{O}/{scn}.jpg'), [cv2.IMWRITE_JPEG_QUALITY, 95])
json.dump(man, open('media-src/clean/manifest.json', 'w'), ensure_ascii=False, indent=1)
print('ok')
