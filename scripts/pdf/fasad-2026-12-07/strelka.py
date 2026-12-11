#!/usr/bin/env python3
"""Karniz, tyaga va kapitel sahnasida mahsulot turgan joyni kichik strelka bilan ko'rsatish (2026-12-08, egasi: «karnizlar rasmda qayerda
ishlatilgani bilinmay qolyapti — kichkina bilinar-bilinmas strelka»).

    python3 strelka.py qolip    <kirish.pdf> <chiqish.pdf>
    python3 strelka.py mahsulot <kirish.pdf> <chiqish.pdf>
    python3 strelka.py sayt <mahsulot.pdf (strelkasiz)>       # sayt: r_04.jpg, -scene(-sm)-3d.webp, /ready -fasad.webp (SIFT bilan o'sha joy)

Strelka VEKTOR (sahna rasmi qayta kodlanmaydi): sahna klipi ichida, rasm `cm` idan hisoblangan joyda — qizil (#d7262e)
ingichka chiziq, oq hoshiya. Uchi (TIP) — sahna rasmi pikselida, ko'z bilan tanlangan (karniz profilining yuzi);
dumi (ANG, gradus, ekran o'qlarida: 0 = o'ngga, 90 = pastga) bo'sh devor tomonga. Sahna rasmi almashsa — TIP ni qayta tanlang.
"""
import math, os, re, sys
import pikepdf

# sahna rasmi pikselida (W×H — mahsulot katalogidagi o'lcham), egasining asl renderlari
TIP = {  # kod: (x, y, ANG)
    'PL-006': (745, 880, -150),   # 2026-12-08 egasi: pilyastr sahnasida ham strelka
    'KRN-004-18': (650, 720, -135),
    'KRN-001': (800, 1625, 55),
    'KRN-003': (600, 700, -60),
    'KRN-002': (600, 640, -60),
    'KRN-004-35': (1100, 640, -120),
    'KRN-005': (1100, 690, -120),
    'KRN-007': (1100, 690, -120),
    'KRN-006': (1100, 640, -120),
    'KRN-008': (1150, 840, 110),
    'KRN-009': (1150, 840, 110),
    'KRN-010': (1150, 840, 110),
    'KRN-011': (1100, 690, 100),
    'KRN-012': (600, 720, 110),
    'NL-001': (1090, 760, 20),
    'NL-003': (560, 900, 170),
    'NL-002': (1105, 1100, 180),
    'KPL-001': (660, 880, 190),
    'KPL-003': (1000, 830, -150),
    'KPL-002': (640, 760, 180),
    'KPL-004': (1060, 930, -45),
    'KPL-005': (700, 610, -100),
    'KPL-007': (930, 885, 0),
    'KPL-006': (700, 940, -100),
    'KPL-008': (1000, 1260, 30),
}
MAHSULOT = {47: 'KRN-004-18', 48: 'KRN-001', 49: 'KRN-003', 50: 'KRN-002', 51: 'KRN-004-35', 52: 'KRN-005',
            53: 'KRN-007', 54: 'KRN-006', 55: 'KRN-008', 56: 'KRN-009', 57: 'KRN-010', 58: 'KRN-011', 59: 'KRN-012',
            61: 'NL-001', 62: 'NL-003', 63: 'NL-002',
            81: 'KPL-001', 82: 'KPL-003', 83: 'KPL-002', 84: 'KPL-004', 85: 'KPL-005', 86: 'KPL-007', 87: 'KPL-006', 88: 'KPL-008'}
QOLIP = {35: 'KRN-005', 36: 'KRN-007', 37: 'KRN-006', 38: 'KRN-008', 39: 'KRN-010', 40: 'NL-001', 41: 'NL-003',
         52: 'KPL-001', 53: 'KPL-002', 54: 'KPL-004', 55: 'KPL-005', 56: 'KPL-007', 57: 'KPL-006'}
L, SW, HALO, HL, HW = 240.0, 5.5, 13.0, 36.0, 17.0  # bet birligida (1 = 0,24 pt): uzunlik, chiziq, oq hoshiya, uch
RED = '0.843 0.149 0.180'


def arrow_ops(tx, ty, ang):
    """(tx, ty) — uch, bet koordinatasida (y pastga). Dum ANG tomonda."""
    a = math.radians(ang); ux, uy = math.cos(a), math.sin(a)          # uchdan dumga
    bx, by = tx + ux * HL, ty + uy * HL                                # uch asosi
    px, py = -uy, ux
    tail = (tx + ux * L, ty + uy * L)
    head = [(tx, ty), (bx + px * HW, by + py * HW), (bx - px * HW, by - py * HW)]
    f = lambda p: f'{p[0]:.2f} {p[1]:.2f}'
    path_line = f'{f(tail)} m {bx:.2f} {by:.2f} l S\n'
    path_head = f'{f(head[0])} m {f(head[1])} l {f(head[2])} l h'
    return (f'q 1 J 1 j 1 1 1 RG {HALO:.1f} w {path_line}1 1 1 rg 1 1 1 RG {HALO - SW:.1f} w {path_head} B Q\n'
            f'q 1 J 1 j {RED} RG {SW:.1f} w {path_line}{RED} rg {path_head} f Q\n').encode()


def patch_pdf(src, dst, pages):
    pdf = pikepdf.open(src)
    for pn, kod in pages.items():
        pg = pdf.pages[pn - 1]
        xs = {str(n): o for n, o in pg.Resources.XObject.items() if o.get('/Subtype') == '/Image'}
        skip = {(2520, 3552), (744, 744), (900, 900), (1400, 1400), (640, 640)}
        n, o = max(((n, o) for n, o in xs.items() if (int(o.Width), int(o.Height)) not in skip),
                   key=lambda t: int(t[1].Width) * int(t[1].Height))
        st = pg.Contents if not isinstance(pg.Contents, pikepdf.Array) else pg.Contents[0]
        cs = st.read_bytes()
        assert b'% sps-strelka' not in cs, (pn, 'allaqachon bor')
        m = re.search(rb'([-\d.]+) 0 0 ([-\d.]+) ([-\d.]+) ([-\d.]+) cm[^Q]*?' + re.escape(n.encode()) + rb' Do\s*Q\s*', cs)
        a, d, e, f = map(float, m.groups())
        W, H = int(o.Width), int(o.Height)
        x, y, ang = TIP[kod]
        # mahsulot katalogidagi o'lchamga nisbatan berilgan — qolip katalogida ham rasm bir xil (±5 px)
        tx = e + a * x / W
        ty = f + d * (1 - y / H)
        ins = b'% sps-strelka\n' + arrow_ops(tx, ty, ang)
        st.write(cs[:m.end()] + ins + cs[m.end():])
        print(pn, kod, n, f'uch {tx:.0f},{ty:.0f}', flush=True)
    pdf.save(dst, object_stream_mode=pikepdf.ObjectStreamMode.generate)




# ---- sayt: rasmlarga «pishirilgan» strelka (PDF'dagi bilan bir joyda; manba — mahsulot katalogidagi sahna) ----
SAYT = {  # kod: (public/3d papkasi, slug)
    'KRN-001': ('krn-001', 'krn-001-18x120-karniz'), 'KRN-002': ('krn-002', 'krn-002-18x120-karniz'),
    'KRN-003': ('krn-003', 'krn-003-18x120-karniz'), 'KRN-004-18': ('krn-004_18', 'krn-004-18x120-karniz'),
    'KRN-004-35': ('krn-004_35', 'krn-004-35x120-karniz'), 'KRN-005': ('krn-005', 'krn-005-35x120-karniz'),
    'KRN-006': ('krn-006', 'krn-006-50x120-karniz'), 'KRN-007': ('krn-007', 'krn-007-35x120-karniz'),
    'KRN-008': ('krn-008', 'krn-008-30x120-karniz'), 'KRN-009': ('krn-009', 'krn-009-25x120-karniz'),
    'KRN-010': ('krn-010', 'krn-010-20x120-karniz'), 'KRN-011': ('krn-011', 'krn-011-45x120-karniz'),
    'KRN-012': ('krn-012', 'krn-012-18x120-karniz'),
    'NL-001': ('nl-001', 'nl-001-15x120-tyaga'), 'NL-002': ('nl-002', 'nl-002-15x120-tyaga'),
    'NL-003': ('nl-003', 'nl-003-15x120-tyaga'),
    'KPL-001': ('kpl-001', 'kpl-001-15-kapitel-baza'), 'KPL-002': ('kpl-002', 'kpl-002-20-kapitel-baza'),
    'KPL-003': ('kpl-003', 'kpl-003-25-kapitel-baza'), 'KPL-004': ('kpl-004', 'kpl-004-30-kapitel-baza'),
    'KPL-005': ('kpl-005', 'kpl-005-40-kapitel-baza'), 'KPL-006': ('kpl-006', 'kpl-006-50-kapitel-baza'),
    'KPL-007': ('kpl-007', 'kpl-007-15-kapitel-baza'), 'KPL-008': ('kpl-008', 'kpl-008-30-kapitel-baza'),
}


# r_04 (QR 3D sahifa) ba'zan katalogdagidan BOSHQA render: KRN-003 — boshqa sahna (o'tkaziladi); NL-002 — kamera biroz boshqa,
# gomografiya ~80 px adashadi → uch qo'lda (rasm pikselida, ko'z bilan tekshirilgan).
SAYT_SKIP = {('KRN-003', 'r_04.jpg')}
SAYT_TIP = {('NL-002', 'r_04.jpg'): (885, 804)}


def _homography(src, dst):
    import cv2, numpy as np
    def g(a):
        s = 1600 / max(a.shape[:2]); return cv2.cvtColor(cv2.resize(a, None, fx=s, fy=s, interpolation=cv2.INTER_AREA), cv2.COLOR_RGB2GRAY), s
    gs, ss = g(src); gd, sd = g(dst)
    sift = cv2.SIFT_create(6000)
    ks, ds = sift.detectAndCompute(gs, None); kd, dd = sift.detectAndCompute(gd, None)
    m = [a for a, b in (x for x in cv2.BFMatcher().knnMatch(ds, dd, k=2) if len(x) == 2) if a.distance < 0.7 * b.distance]
    if len(m) < 12: return None, 0
    H, mask = cv2.findHomography(np.float32([ks[a.queryIdx].pt for a in m]) / ss,
                                 np.float32([kd[a.trainIdx].pt for a in m]) / sd, cv2.RANSAC, 3.0)
    return H, int(mask.sum()) if H is not None else 0


def draw_arrow(im, tip, tail, k):
    """PIL rasm ustiga strelka (3× supersampling). k — bet birligidan pikselga masshtab."""
    from PIL import Image, ImageDraw
    S = 3; W, H = im.size
    ov = Image.new('RGBA', (W * S, H * S), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    tx, ty = tip[0] * S, tip[1] * S; ex, ey = tail[0] * S, tail[1] * S
    ln = math.hypot(ex - tx, ey - ty); ux, uy = (ex - tx) / ln, (ey - ty) / ln; px, py = -uy, ux
    hl, hw = HL * k * S, HW * k * S
    bx, by = tx + ux * hl, ty + uy * hl
    head = [(tx, ty), (bx + px * hw, by + py * hw), (bx - px * hw, by - py * hw)]
    for col, w, grow in (((255, 255, 255, 255), HALO * k * S, (HALO - SW) / 2 * k * S), ((215, 38, 46, 255), SW * k * S, 0)):
        d.line([(ex, ey), (bx, by)], fill=col, width=max(1, round(w)))
        r = w / 2; d.ellipse([ex - r, ey - r, ex + r, ey + r], fill=col)
        hh = head
        if grow:  # oq hoshiya uchun uch biroz kattaroq
            cx, cy = sum(x for x, _ in head) / 3, sum(y for _, y in head) / 3
            hh = [(cx + (x - cx) * (1 + grow / hw), cy + (y - cy) * (1 + grow / hw)) for x, y in head]
        d.polygon(hh, fill=col)
    ov = ov.resize((W, H), Image.LANCZOS)
    out = im.convert('RGBA'); out.alpha_composite(ov); return out.convert('RGB')


def sayt(mahsulot_pdf, only=None, only_file=None):
    import numpy as np
    from pikepdf import PdfImage
    from PIL import Image
    R = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
    sys.path.insert(0, os.path.join(R, 'scripts', 'extract'))
    from cutout_2027 import encode_webp
    pdf = pikepdf.open(mahsulot_pdf)
    page_of = {v: k for k, v in MAHSULOT.items()}
    skip = {(2520, 3552), (744, 744), (900, 900), (1400, 1400), (640, 640)}
    for kod, (d3, slug) in SAYT.items():
        if only and kod not in only: continue
        pg = pdf.pages[page_of[kod] - 1]
        n, o = max(((n, o) for n, o in pg.Resources.XObject.items() if o.get('/Subtype') == '/Image'
                    and (int(o.Width), int(o.Height)) not in skip), key=lambda t: int(t[1].Width) * int(t[1].Height))
        src = np.asarray(PdfImage(o).as_pil_image().convert('RGB'))
        st = pg.Contents if not isinstance(pg.Contents, pikepdf.Array) else pg.Contents[0]
        acm = float(re.search(rb'([-\d.]+) 0 0 [-\d.]+ [-\d.]+ [-\d.]+ cm[^Q]*?' + re.escape(str(n).encode()) + rb' Do', st.read_bytes()).group(1))
        upx = acm / src.shape[1]                     # bet birligi / sahna pikseli
        x, y, ang = TIP[kod]; a = math.radians(ang)
        tail = (x + math.cos(a) * L / upx, y + math.sin(a) * L / upx)
        targets = [f'{R}/public/3d/{d3}/r_04.jpg', f'{R}/public/catalog/2027/tayyor-{slug}-tayyor-fasad.webp',
                   f'{R}/public/catalog/2027/fasad_dekor-{slug}-scene-3d.webp', f'{R}/public/catalog/2027/fasad_dekor-{slug}-scene-sm-3d.webp']
        for t in targets:
            if not os.path.exists(t) or (kod, os.path.basename(t)) in SAYT_SKIP: continue
            if only_file and os.path.basename(t) != only_file: continue
            im = Image.open(t).convert('RGB'); dst = np.asarray(im)
            Hm, inl = _homography(src, dst)
            if Hm is None or inl < 25:
                print(kod, os.path.basename(t), 'moslash yo\'q — o\'tkazildi', inl); continue
            p = np.float32([[x, y, 1], [tail[0], tail[1], 1]]) @ Hm.T; p = p[:, :2] / p[:, 2:]
            (tx, ty), (ex, ey) = p
            if (kod, os.path.basename(t)) in SAYT_TIP:
                nx, ny = SAYT_TIP[(kod, os.path.basename(t))]; ex, ey, tx, ty = ex - tx + nx, ey - ty + ny, nx, ny
            if not (0 <= tx < im.width and 0 <= ty < im.height):
                print(kod, os.path.basename(t), 'uch kadrdan tashqarida — o\'tkazildi'); continue
            k = math.hypot(ex - tx, ey - ty) / L
            out = draw_arrow(im, (tx, ty), (ex, ey), k)
            if t.endswith('.jpg'):
                out.save(t, 'JPEG', quality=95, subsampling=0, optimize=True)
            else:
                tmp = '/tmp/strelka.png'; out.save(tmp); encode_webp(['convert', tmp], t, 92); os.remove(tmp)
            print(kod, os.path.basename(t), f'inlier {inl}, uch {tx:.0f},{ty:.0f}', flush=True)


if __name__ == '__main__':
    mode = sys.argv[1]
    if mode == 'sayt':  # ixtiyoriy: KOD ... va --fayl r_04.jpg (faqat shu rasm; qayta yurgizishda strelka ikki marta chizilmasin)
        args = sys.argv[3:]; f = None
        if '--fayl' in args: i = args.index('--fayl'); f = args[i + 1]; args = args[:i] + args[i + 2:]
        sayt(sys.argv[2], set(args) or None, f)
    else:
        patch_pdf(sys.argv[2], sys.argv[3], QOLIP if mode == 'qolip' else MAHSULOT)
