#!/usr/bin/env python3
"""Bosmaxona uchun nusxa: har tomondan 3 mm vylet (bleed) + kesish belgilari + TrimBox/BleedBox (2026-12-08).

    python3 scripts/pdf/bosma_vylet.py <MAX.pdf> <chiqish.pdf> [--vylet-mm 3] [--belgi-mm 10]

Betning o'z vyleti bo'lsa (TrimBox) — o'shanisi ishlatiladi. Aks holda vylet — bet mazmunining chetdan ko'zgu aksi (vektor, rasmlar qayta kodlanmaydi): fon rasmlari chetga qadar davom etadi,
kesishda 1–2 mm siljish oq chiziq qoldirmaydi. Bet o'lchami (TrimBox) o'zgarmaydi; MediaBox = vylet + belgi maydoni.
Ranglar RGB holida qoladi (bosmaxona RIP'i o'z profiliga o'tkazadi); CMYK kerak bo'lsa — bosmaxona profili bilan alohida.
"""
import argparse
import pikepdf
from pikepdf import Name, Dictionary, Array

MM = 72 / 25.4


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('src'); ap.add_argument('dst')
    ap.add_argument('--vylet-mm', type=float, default=3.0)
    ap.add_argument('--belgi-mm', type=float, default=10.0)
    a = ap.parse_args()
    b, m = a.vylet_mm * MM, a.belgi_mm * MM
    o = b + m
    pdf = pikepdf.open(a.src)
    for pg in pdf.pages:
        assert int(pg.obj.get('/Rotate', 0)) == 0
        x0, y0, x1, y1 = [float(v) for v in pg.mediabox]
        # betda o'z vyleti bormi (TrimBox MediaBox'dan ≥ vylet ichkarida, masalan fasad qoliplari katalogi)?
        # Shunda ko'zgu aks kerak emas va kesish o'lchami TrimBox bo'ladi (2026-12-26: MediaBox olinib, bet 6 mm katta chiqqan edi)
        t = [float(v) for v in pg.trimbox]
        ichki = min(t[0] - x0, t[1] - y0, x1 - t[2], y1 - t[3]) >= b - 0.1
        mx0, my0, mx1, my1 = x0, y0, x1, y1
        if ichki:
            x0, y0, x1, y1 = t
        W, H = x1 - x0, y1 - y0
        # forma — bet mazmunining NUSXASI (pg.as_form_xobject() bet oqimining o'zini qaytaradi va Contents almashganda
        # forma o'zini chizadigan bo'lib qolardi — natija bo'sh bet)
        c = pg.obj.Contents
        data = b''.join(x.read_bytes() for x in c) if isinstance(c, Array) else c.read_bytes()
        form = pdf.make_stream(data)
        form.Type = Name.XObject; form.Subtype = Name.Form
        form.BBox = Array([mx0, my0, mx1, my1])
        form.Resources = pg.obj.Resources
        if '/Group' in pg.obj: form.Group = pg.obj.Group
        if x0 or y0:
            form.Matrix = Array([1, 0, 0, 1, -x0, -y0])
        # (cm matritsasi, klip to'rtburchagi) — markaz va 8 ta ko'zgu bo'lak
        L, R, B, T = m, o + W + b, m, o + H + b
        parts = [((1, 0, 0, 1, o, o), (o, o, W, H)),
                 ((-1, 0, 0, 1, o, o), (L, o, b, H)), ((-1, 0, 0, 1, o + 2 * W, o), (o + W, o, b, H)),
                 ((1, 0, 0, -1, o, o), (o, B, W, b)), ((1, 0, 0, -1, o, o + 2 * H), (o, o + H, W, b)),
                 ((-1, 0, 0, -1, o, o), (L, B, b, b)), ((-1, 0, 0, -1, o + 2 * W, o), (o + W, B, b, b)),
                 ((-1, 0, 0, -1, o, o + 2 * H), (L, o + H, b, b)), ((-1, 0, 0, -1, o + 2 * W, o + 2 * H), (o + W, o + H, b, b))]
        if ichki:
            parts = [((1, 0, 0, 1, o, o), (m, m, W + 2 * b, H + 2 * b))]
        ops = []
        for cm, (cx, cy, cw, ch) in parts:
            ops.append(f'q {cx:.4f} {cy:.4f} {cw:.4f} {ch:.4f} re W n {" ".join(f"{v:.4f}" for v in cm)} cm /P Do Q')
        # kesish belgilari: trim chiziqlari davomida, vyletdan tashqarida (0,25 pt, qora — 4 rangda registratsiya)
        g = 2.0  # vylet chetidan bo'shliq
        ops.append('q 0.25 w 1 1 1 1 K')
        for x in (o, o + W):
            ops.append(f'{x:.4f} 0 m {x:.4f} {m - g:.4f} l S {x:.4f} {o + H + b + g:.4f} m {x:.4f} {o + H + o:.4f} l S')
        for y in (o, o + H):
            ops.append(f'0 {y:.4f} m {m - g:.4f} {y:.4f} l S {o + W + b + g:.4f} {y:.4f} m {o + W + o:.4f} {y:.4f} l S')
        ops.append('Q')
        pg.obj.Contents = pdf.make_stream('\n'.join(ops).encode())
        pg.obj.Resources = Dictionary(XObject=Dictionary(P=form))
        for k in ('/Annots', '/CropBox', '/ArtBox'):
            if k in pg.obj: del pg.obj[k]
        pg.obj.MediaBox = Array([0, 0, W + 2 * o, H + 2 * o])
        pg.obj.BleedBox = Array([m, m, W + o + b, H + o + b])
        pg.obj.TrimBox = Array([o, o, o + W, o + H])
    pdf.save(a.dst, object_stream_mode=pikepdf.ObjectStreamMode.generate)


if __name__ == '__main__':
    main()
