#!/usr/bin/env python3
"""Termopanel / bilayn / dekor: mahsulot rasmi = egasining studiya renderi, o'z foni bilan, kesilmagan (2026-12-08, egasi:
«o'sha mahsulotlarni o'zini beraman» — karnizdagi kabi). AI ham, generatsiya ham yo'q — faqat masshtab va joylash.

    python3 egasi_studiya.py <egasi papkasi> sayt
    python3 egasi_studiya.py <egasi papkasi> qolip    <kirish MAX.pdf> <chiqish.pdf>
    python3 egasi_studiya.py <egasi papkasi> mahsulot <kirish MAX.pdf> <chiqish.pdf>

Kodga moslash fayl nomidagi raqam bo'yicha EMAS (egasining raqamlari boshqacha: 4.png = uchburchak = FSD-005), naqsh
bo'yicha — saytdagi joriy rasm bilan ko'z bilan solishtirilgan. Studiya renderi yo'q: TP-011 (20×40), BP-005 (30×120),
FSD-008, FSD-013 (faqat oq fonli old/yon ko'rinish bor) — ularga tegilmaydi.

sayt: qolip sahifasi `<bo'lim>-<slug>-mahsulot-3d.webp` (1200 kvadrat), /ready `tayyor-<slug>-tayyor-scene(-sm).webp`
(2000 / 600). Fayl nomlari o'zgarmaydi → baza sync kerak emas.
qolip: o'ng pastdagi «ИЗДЕЛИЕ» oynasi (1400×1400). mahsulot: chap yarim betdagi mahsulot — davriy fon ustida
yumaloq burchakli kartochka (karniz_mahsulot_pdf.py bilan bir xil usul).
"""
import io, os, sys
import numpy as np
import pikepdf
from pikepdf import Name, PdfImage
from PIL import Image, ImageDraw

H = os.path.dirname(os.path.abspath(__file__))
R = os.path.abspath(os.path.join(H, '..', '..', '..'))
sys.path.insert(0, os.path.join(R, 'scripts', 'extract'))
sys.path.insert(0, os.path.join(R, 'scripts', '3d', 'sahna', 'karniz-2026-12-07'))
from egasi_render import square  # noqa: E402
from cutout_2027 import encode_webp  # noqa: E402

# kod: (egasi papkasidagi fayl, slug, sayt bo'lim prefiksi)
SRC = {
    'TP-001': ('30x60_kirpich.jpg', 'tp-001-30x60-kirpich', 'termopanel'),
    'TP-002': ('30x60_gladkiy.jpg', 'tp-002-30x60-gladkiy', 'termopanel'),
    'TP-003': ('30x60_bilayn.jpg', 'tp-003-30x60-beeline', 'termopanel'),
    'TP-004': ('30x60_kuba.jpg', 'tp-004-30x60-kuba', 'termopanel'),
    'TP-005': ('25x50_tekis_faska.jpg', 'tp-005-25x50-pryamaya', 'termopanel'),
    'TP-006': ('25x50_dumaloq_faska.jpg', 'tp-006-25x50-kruglaya', 'termopanel'),
    'TP-007': ('25x50_kirpich.jpg', 'tp-007-25x50-kirpich', 'termopanel'),
    'TP-008': ('25x50_3d.jpg', 'tp-008-25x50-3d', 'termopanel'),
    'TP-009': ('25x50_brilliant.jpg', 'tp-009-25x50-brilliant', 'termopanel'),
    'TP-010': ('25x50_bilayn.jpg', 'tp-010-25x50-beeline', 'termopanel'),
    'TP-012': ('25x50_labirint.jpg', 'tp-012-25x50-labirint', 'termopanel'),
    'BP-001': ('120x40/BP-001.jpg', 'bp-001-120x40-beeline-1', None),
    'BP-002': ('120x40/BP-002.jpg', 'bp-002-120x40-beeline-2', None),
    'BP-003': ('120x40/BP-003.jpg', 'bp-003-120x40-beeline-3', None),
    'BP-004': ('120x40/BP-004.jpg', 'bp-004-120x40-beeline-4', None),
    'FSD-001': ('dekor2/fsd001.jpg', 'fsd-001-120x40-dekor-1', 'fasad_dekor'),
    'FSD-002': ('dekor2/fsd002.jpg', 'fsd-002-120x40-dekor-2', 'fasad_dekor'),
    'FSD-003': ('dekor2/fsd003.jpg', 'fsd-003-120x40-dekor-3', 'fasad_dekor'),
    'FSD-004': ('dekor2/fsd004.jpg', 'fsd-004-120x40-dekor-4', 'fasad_dekor'),
    'FSD-005': ('dekor2/fsd005.jpg', 'fsd-005-120x40-dekor-5', 'fasad_dekor'),
    'FSD-006': ('dekor2/fsd006.jpg', 'fsd-006-120x40-dekor-6', 'fasad_dekor'),
    'FSD-007': ('dekor2/fsd007.jpg', 'fsd-007-120x40-dekor-7', 'fasad_dekor'),
    'FSD-009': ('dekor/FSD-009.jpg', 'fsd-009-100x50-dekor-1', 'fasad_dekor'),
    'FSD-010': ('dekor/FSD-010.jpg', 'fsd-010-100x50-dekor-2', 'fasad_dekor'),
    'FSD-011': ('dekor/FSD-011.jpg', 'fsd-011-100x50-dekor-3', 'fasad_dekor'),
    'FSD-012': ('dekor/FSD-012.jpg', 'fsd-012-80x40-dekor-1', 'fasad_dekor'),
    'FSD-014': ('dekor/FSD-014.jpg', 'fsd-014-80x40-dekor-3', 'fasad_dekor'),
    'FSD-015': ('50x50_romb.jpg', 'fsd-015-50x50-dekor-1', 'fasad_dekor'),
    'FSD-016': ('50x50_3d.jpg', 'fsd-016-50x50-dekor-2', 'fasad_dekor'),
}
# bet → kod. Birlashgan betlarda (11: TP-001+TP-007, 12: TP-003+TP-010, 13: TP-002+TP-005+TP-011) birinchi kod (30×60).
QOLIP = {11: 'TP-001', 12: 'TP-003', 13: 'TP-002', 14: 'TP-004', 15: 'TP-006', 16: 'TP-008', 17: 'TP-009', 18: 'TP-012',
         19: 'FSD-001', 20: 'FSD-003', 21: 'FSD-002', 22: 'FSD-004', 23: 'FSD-005', 24: 'FSD-007', 25: 'FSD-006',
         27: 'FSD-009', 28: 'FSD-011', 29: 'FSD-010', 30: 'FSD-012', 32: 'FSD-015', 33: 'FSD-014', 34: 'FSD-016'}
MAHSULOT = {15: 'TP-001', 16: 'TP-003', 17: 'TP-002', 18: 'TP-004', 19: 'TP-006', 20: 'TP-008', 21: 'TP-009', 22: 'TP-012',
            24: 'BP-001', 25: 'BP-003', 26: 'BP-002', 27: 'BP-004',
            30: 'FSD-001', 31: 'FSD-003', 32: 'FSD-002', 33: 'FSD-004', 34: 'FSD-005', 35: 'FSD-007', 36: 'FSD-006',
            38: 'FSD-009', 39: 'FSD-011', 40: 'FSD-010', 41: 'FSD-012', 43: 'FSD-015', 44: 'FSD-014', 45: 'FSD-016'}
PERIOD = 504  # mahsulot katalogi chap yarim fonining tik davri


def jpeg(im, q):
    b = io.BytesIO(); im.convert('RGB').save(b, 'JPEG', quality=q, subsampling=0, optimize=True); return b.getvalue()


def put(xo, im, q=95):
    xo.write(jpeg(im, q), filter=Name.DCTDecode); xo.Width, xo.Height = im.size
    xo.ColorSpace = Name.DeviceRGB; xo.BitsPerComponent = 8
    for k in ('/DecodeParms', '/SMask', '/Decode'):
        if k in xo: del xo[k]


def webp(im, dst, q=92):
    tmp = '/tmp/egasi_studiya.png'; im.save(tmp)
    assert encode_webp(['convert', tmp], dst, q), dst
    os.remove(tmp)


def sayt(E):
    out = os.path.join(R, 'public', 'catalog', '2027')
    for kod, (f, slug, pre) in SRC.items():
        sq = square(f'{E}/{f}', 2000)
        if pre:
            dst = f'{out}/{pre}-{slug}-mahsulot-3d.webp'
            if os.path.exists(dst): webp(sq.resize((1200, 1200), Image.LANCZOS), dst)
        for size, suf in ((2000, 'scene'), (600, 'scene-sm')):
            dst = f'{out}/tayyor-{slug}-tayyor-{suf}.webp'
            assert os.path.exists(dst), dst
            webp(sq if size == 2000 else sq.resize((size, size), Image.LANCZOS), dst)
        print(kod, 'sayt ok', flush=True)


def qolip(E, src, dst):
    pdf = pikepdf.open(src)
    for pn, kod in QOLIP.items():
        pg = pdf.pages[pn - 1]
        ins = [o for o in pg.Resources.XObject.values() if o.get('/Subtype') == '/Image' and (int(o.Width), int(o.Height)) == (1400, 1400)]
        assert len(ins) == 1, (pn, len(ins))
        put(ins[0], square(f'{E}/{SRC[kod][0]}', 1400), 96)
        print(pn, kod, 'ИЗДЕЛИЕ ok', flush=True)
    pdf.save(dst, object_stream_mode=pikepdf.ObjectStreamMode.generate)


def clean_bg(a):
    """Sarlavha ostidan mahsulot turgan qatorlarni fonning tik davri bilan almashtiradi (karniz_mahsulot_pdf.py dagi kabi)."""
    Hh = a.shape[0]
    col = a[:, a.shape[1] // 2].sum(1)
    head = int(np.where(col[:440] < 400)[0].max()) + 1
    # Mahsulot qatorlari — fon palitrasidan (sarlavha ostidagi toza tasmadagi eng ko'p 6 rang) farqli piksel ko'p qatorlar.
    # Davr bilan solishtirish (karniz usuli) bir tekis mahsulotda (30×60 «Гладкий») ishlamaydi: mahsulot 2,6 davr baland,
    # o'rtasidagi qatorlar o'z nusxasiga teng chiqadi va eski mahsulotning pastki yarmi qolib ketardi.
    q, cnt = np.unique(a[head + 20:head + 140].reshape(-1, 3) // 4, axis=0, return_counts=True)
    pal = q[np.argsort(-cnt)[:6]] * 4 + 2
    d = np.min([np.abs(a - c).sum(2) for c in pal], axis=0)
    rows = np.where((d[:3000] > 24).sum(1) > 30)[0]
    rows = rows[rows > head + 20]
    y0, y1 = head + 60, min(Hh - 1, int(rows.max()) + 40)
    out = a.copy()
    for y in range(y0, y1 + 1):
        s = y
        while s <= y1: s += PERIOD
        if s >= Hh:
            s = y
            while s >= y0: s -= PERIOD
            assert s > head + 60, (y, s)
        out[y] = a[s]
    return out, (y0, y1)


def card(path, size=(2150, 1460)):
    im = Image.open(path).convert('RGB')
    k = min(size[0] / im.width, size[1] / im.height)
    im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS).convert('RGBA')
    m = Image.new('L', im.size, 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, im.width - 1, im.height - 1), radius=36, fill=255)
    im.putalpha(m)
    return im


def mahsulot(E, src, dst):
    pdf = pikepdf.open(src)
    for pn, kod in MAHSULOT.items():
        pg = pdf.pages[pn - 1]
        left = [o for o in pg.Resources.XObject.values() if o.get('/Subtype') == '/Image' and (int(o.Width), int(o.Height)) == (2520, 3552)]
        assert len(left) == 1, pn
        a = np.asarray(PdfImage(left[0]).as_pil_image().convert('RGB')).astype(np.int16)
        bg, (y0, y1) = clean_bg(a)
        bg = Image.fromarray(bg.astype(np.uint8)).convert('RGBA')
        p = card(f'{E}/{SRC[kod][0]}')
        cy = max((y0 + y1) // 2, y0 + p.height // 2)
        bg.alpha_composite(p, (1260 - p.width // 2, cy - p.height // 2))
        put(left[0], bg, 94)
        print(pn, kod, 'fon qatorlari', y0, y1, flush=True)
    pdf.save(dst, object_stream_mode=pikepdf.ObjectStreamMode.generate)


if __name__ == '__main__':
    E, mode = sys.argv[1], sys.argv[2]
    {'sayt': lambda: sayt(E), 'qolip': lambda: qolip(E, *sys.argv[3:5]), 'mahsulot': lambda: mahsulot(E, *sys.argv[3:5])}[mode]()
