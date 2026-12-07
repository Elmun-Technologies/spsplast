#!/usr/bin/env python3
"""Fasad MAHSULOT katalogi, karniz betlari (52–55, 57): mahsulot rasmi, profil chizmasi va sahna — qolip suratidagi
profildan (2026-12-07; qolip katalogidagi 35–39-betlar bilan bir xil manba: scripts/3d/sahna/karniz-2026-12-07/).
Avval bu betlarda katalog agentining boshqa profilli renderlari turgan edi — qolipga mos emas.

  python3 karniz_mahsulot_pdf.py <kirish MAX.pdf> <chiqish.pdf> <render papkasi>
Render papkasi: sk/<KOD>.png (900 px chizma), tileL_<KOD>.png (shaffof «изделие», 2600 px), scene_<KOD>.jpg (tik sahna).

Chap yarim bet — bitta 2520×3552 rasm (sarlavha + g'isht fon + mahsulot bir rasmda). Mahsulot turgan qatorlar fonning
tik davri (504 px, pastdagi toza qatorlardan) bilan to'ldiriladi, ustiga yangi mahsulot qo'yiladi. KRN-009 (56-bet) —
qolip surati yo'q, tegilmaydi. 2026-12-08: mahsulot = egasining studiya renderi (egasi_render.py), 51-bet KRN-004-35 ham.
"""
import io, os, re, sys
import numpy as np
import pikepdf
from pikepdf import Name, PdfImage
from PIL import Image

SRC, DST, R = sys.argv[1:4]
# 2026-12-08 (egasi): sahna = egasining asl renderi («after»), generatsiya qilingan sahna QO'YILMAYDI — faqat chizma va изделие.
SAHNA = False
PAGES = {51: 'KRN-004-35', 52: 'KRN-005', 53: 'KRN-007', 54: 'KRN-006', 55: 'KRN-008', 57: 'KRN-010'}
PERIOD = 504


def jpeg(im, q=95):
    b = io.BytesIO(); im.convert('RGB').save(b, 'JPEG', quality=q, subsampling=0, optimize=True); return b.getvalue()


def put(xo, im, q=95):
    xo.write(jpeg(im, q), filter=Name.DCTDecode); xo.Width, xo.Height = im.size
    xo.ColorSpace = Name.DeviceRGB; xo.BitsPerComponent = 8
    for k in ('/DecodeParms', '/SMask', '/Decode'):
        if k in xo: del xo[k]


def clean_bg(a):
    """a: H×W×3 int16. Sarlavha ostidan mahsulot qatorlarini davriy fon bilan almashtiradi."""
    H = a.shape[0]
    col = a[:, a.shape[1] // 2].sum(1)
    head = int(np.where(col[:440] < 400)[0].max()) + 1          # to'q ko'k sarlavha tasmasi tugaydigan qator (~388; pastda mahsulotning to'q joyi chalg'itadi)
    bad = []
    for y in range(head + 60, H):
        ys = y + PERIOD if y + PERIOD < H else y - PERIOD
        if (np.abs(a[y] - a[ys]).sum(1) > 45).sum() > 20: bad.append(y)
    # yuqori chegara har doim sarlavha ostidan: oldingi mahsulotning tepasi davr bilan bir xil chiqib qolishi mumkin (53-bet)
    y0, y1 = head + 60, min(H - 1, max(bad) + 24)
    out = a.copy()
    for y in range(y0, y1 + 1):
        s = y
        while s <= y1: s += PERIOD
        if s >= H:
            s = y
            while s >= y0: s -= PERIOD
            assert s > head + 60, (y, s)
        out[y] = a[s]
    return out, (y0, y1)


def product(code, size=(2150, 1380)):
    if os.path.exists(f'{R}/full_{code}.jpg'):  # 2026-12-08: studiya renderi o'z foni bilan, yumaloq burchakli kartochka
        im = Image.open(f'{R}/full_{code}.jpg').convert('RGB')
        k = min(size[0] / im.width, size[1] / im.height)
        im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS).convert('RGBA')
        m = Image.new('L', im.size, 0)
        from PIL import ImageDraw
        ImageDraw.Draw(m).rounded_rectangle((0, 0, im.width - 1, im.height - 1), radius=36, fill=255)
        im.putalpha(m)
        return im
    im = Image.open(f'{R}/tileL_{code}.png').convert('RGBA')
    im = im.crop(im.getchannel('A').getbbox())
    k = min(size[0] / im.width, size[1] / im.height)
    return im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)


pdf = pikepdf.open(SRC)
for pn, code in PAGES.items():
    pg = pdf.pages[pn - 1]
    xs = {str(n): o for n, o in pg.Resources.XObject.items() if o.get('/Subtype') == '/Image'}
    left = [o for o in xs.values() if (int(o.Width), int(o.Height)) == (2520, 3552)][0]
    sk = next((o for o in xs.values() if (int(o.Width), int(o.Height)) == (900, 900)), None)
    sn = [n for n, o in xs.items() if int(o.Width) > 2000 and int(o.Height) < 1600][0]
    a = np.asarray(PdfImage(left).as_pil_image().convert('RGB')).astype(np.int16)
    bg, (y0, y1) = clean_bg(a)
    bg = Image.fromarray(bg.astype(np.uint8)).convert('RGBA')
    p = product(code)
    cx, cy = 1260, max((y0 + y1) // 2, y0 + p.height // 2)  # kartochka sarlavha tasmasiga chiqmasin
    bg.alpha_composite(p, (cx - p.width // 2, cy - p.height // 2))
    put(left, bg, 94)
    if sk is not None and os.path.exists(f'{R}/sk/{code}.png'): put(sk, Image.open(f'{R}/sk/{code}.png'))  # KRN-004-35: chizma yo'q — asli qoladi
    if SAHNA:
        put(xs[sn], Image.open(f'{R}/scene_{code}.jpg'), 95)
        # sahna: eski yotiq rasm o'ng yarimdagi klip ichida kesilgan edi — tik sahna klip qutisini to'liq qoplaydi
        st = pg.Contents if not isinstance(pg.Contents, pikepdf.Array) else pg.Contents[0]
        cs = st.read_bytes()
        clip = re.search(rb'q\s+([\d.]+) 0 ([\d.]+) ([\d.]+) re\s+W\*\s+n\s+q\s+[-\d. ]+ cm[^Q]*?' + re.escape(sn.encode()) + rb' Do', cs)
        x0, w, h = (float(v) for v in clip.groups())
        old = re.search(rb'([-\d.]+ 0 0 [-\d.]+ [-\d.]+ [-\d.]+) cm([^Q]*?)' + re.escape(sn.encode()) + rb' Do', cs[clip.start():])
        a_, b_ = clip.start() + old.start(1), clip.start() + old.end(1)
        st.write(cs[:a_] + f'{w:.4f} 0 0 -{h:.4f} {x0:.4f} {h:.4f}'.encode() + cs[b_:])
    print(pn, code, 'fon qatorlari', y0, y1, flush=True)
pdf.save(DST, object_stream_mode=pikepdf.ObjectStreamMode.generate)
print('saved', DST)
