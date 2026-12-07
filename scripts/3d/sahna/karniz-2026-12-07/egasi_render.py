"""Karniz mahsulot rasmi = egasining renderi (2026-12-08). AI ham, 3D ham yo'q — faqat kesish va joylash.

    python3 egasi_render.py <egasi papkasi> <chiqish papkasi> [--mask KOD=niqob.png ...]

Chiqish (sayt.py, karniz_pdf.py, karniz_mahsulot_pdf.py, karniz_ready_sayt.py shu papkani o'qiydi):
  tileL_<KOD>.png  2600×2600, alfa, 6% hoshiya   tile_<KOD>.png  1400×1400
  cast_<KOD>.jpg   1400×1400 — studiya renderi o'z och fonida (kesilmagan; egasi 2026-12-08), PNG renderda fon (17,17,17)
  sq_<KOD>.jpg     2000×2000 studiya renderi (sayt), full_<KOD>.jpg — renderning o'zi (mahsulot katalogi)   (sk/ — chizmalar alohida ko'chiriladi)

PNG renderlar (3508×2480 RGBA): shaffof joyda RGB = osmon rangi — yarim shaffof chet piksellari eng yaqin
to'liq piksel rangi bilan almashtiriladi (aks holda to'q fonda ko'k hoshiya). JPG studiya renderlari: niqob
berilmasa `niqob/<KOD>.png`, u ham bo'lmasa rembg isnet-general-use (ankerlar ham saqlanadi).
"""
import os
import sys
import numpy as np
from PIL import Image
from scipy.ndimage import distance_transform_edt

SRC = {  # egasining studiya renderlari (2026-12-08: «hammasi shunaqa bo'lsin»); kodga moslash profil shakli bo'yicha,
    # fayl nomidagi raqam egasining o'z belgisi. Avval 005/006/007 uchun 06/07/03 PNG renderlari (to'q kulrang uchli) turgan.
    'KRN-005': '12_3_karniz.jpg',
    'KRN-006': '14_1_karniz.jpg',
    'KRN-007': '13_2_karniz.jpg',
    'KRN-008': '08_30x120_karniz.jpg',
    'KRN-010': '09_20x120_karniz.jpg',
    'KRN-004-35': '10_6_karniz.jpg',
}


def rgba(path, mask=None):
    im = Image.open(path)
    if im.mode == 'RGBA':
        a = np.array(im)
    else:
        rgb = np.array(im.convert('RGB'))
        if mask:
            m = np.array(Image.open(mask).convert('L').resize(im.size))
        else:
            from rembg import new_session, remove
            m = np.array(remove(im.convert('RGB'), session=new_session('isnet-general-use'), only_mask=True))
        a = np.dstack([rgb, m])
    al = a[..., 3]
    al[al < 8] = 0
    full = al >= 250
    if full.any() and not full.all():
        _, (iy, ix) = distance_transform_edt(~full, return_indices=True)
        edge = ~full
        a[..., :3][edge] = a[iy[edge], ix[edge], :3]
    ys, xs = np.where(al > 0)
    return Image.fromarray(a[ys.min():ys.max() + 1, xs.min():xs.max() + 1], 'RGBA')


def fit(im, box):
    s = box / max(im.size)
    return im.resize((max(1, round(im.size[0] * s)), max(1, round(im.size[1] * s))), Image.LANCZOS)


def square(path, size):
    """Studiya renderi o'z foni bilan (kesilmagan, 2026-12-08 egasi): kvadratga — eni size, tepa/past chetdagi qator takrori bilan."""
    im = Image.open(path).convert('RGB')
    im = im.resize((size, round(im.height * size / im.width)), Image.LANCZOS)
    a = np.asarray(im)
    t = (size - a.shape[0]) // 2
    a = np.pad(a, ((t, size - a.shape[0] - t), (0, 0), (0, 0)), mode='edge')
    return Image.fromarray(a)


def main():
    src_dir, out = sys.argv[1], sys.argv[2]
    here = os.path.dirname(os.path.abspath(__file__))
    masks = {k: f'{here}/niqob/{k}.png' for k in SRC if os.path.exists(f'{here}/niqob/{k}.png')}
    masks.update(dict(x.split('=', 1) for x in sys.argv[3:] if '=' in x))
    for kod, f in SRC.items():
        p = rgba(f'{src_dir}/{f}', masks.get(kod))
        for name, size in (('tileL', 2600), ('tile', 1400)):
            c = Image.new('RGBA', (size, size), (0, 0, 0, 0))
            q = fit(p, size * 0.88)
            c.alpha_composite(q, ((size - q.size[0]) // 2, (size - q.size[1]) // 2))
            c.save(f'{out}/{name}_{kod}.png')
        if f.endswith('.jpg'):  # studiya renderi — o'z foni bilan, kesilmagan
            square(f'{src_dir}/{f}', 1400).save(f'{out}/cast_{kod}.jpg', quality=95)
            square(f'{src_dir}/{f}', 2000).save(f'{out}/sq_{kod}.jpg', quality=95)
            Image.open(f'{src_dir}/{f}').convert('RGB').save(f'{out}/full_{kod}.jpg', quality=95)
        else:
            c = Image.new('RGBA', (1400, 1400), (17, 17, 17, 255))
            q = fit(p, 1250)
            c.alpha_composite(q, ((1400 - q.size[0]) // 2, (1400 - q.size[1]) // 2))
            c.convert('RGB').save(f'{out}/cast_{kod}.jpg', quality=95)
        print(kod, f, p.size)


if __name__ == '__main__':
    main()
