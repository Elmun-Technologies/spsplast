#!/usr/bin/env python3
"""Tayyor fasad mahsulotlari: kartochka/sahifa rasmi kattaroq asl PNG'dan (2026-12-02).

  python3 scripts/extract/ready_hires_2026_12_02.py <FASAD_MAHSULOT_fonsiz_PNG papkasi>

Manba: bosma «FASAD MAHSULOT» katalogining fonsiz PNG'lari (katalog agentining paketi, 80 ta, 700–2856 px; repoda yo'q).
`tayyor-<slug>-scene.webp` avval 1100 px edi — endi manba yetgancha, 2000 px gacha (kattalashtirilmaydi, AI yo'q);
`-scene-sm.webp` 600 px, shu manbadan qayta kichraytiriladi. Fayl nomlari o'zgarmaydi → baza sync kerak emas.
Manbasi 1100 px dan kichik mahsulotlarga tegilmaydi.
"""
import json, os, subprocess, sys, unicodedata
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(ROOT, "public", "catalog", "2027")
SRC = sys.argv[1]
PAD = 0.06
add = json.load(open(os.path.join(ROOT, "scripts", "catalog-add-2026-11-23-tayyor-fasad.json")))["add"]
files = {unicodedata.normalize("NFC", f): f for f in os.listdir(SRC) if f.lower().endswith(".png")}

def pick(m):
    code = m["code"]
    size = m["name"]["ru"].split(" ")[0].replace("×", "x")       # "120×40 Декор 1" -> "120x40"
    c = [f for f in files if f.startswith(code + "_")]
    if len(c) > 1: c = [f for f in c if f"_{size}_" in f]
    assert len(c) == 1, (code, size, c)
    return os.path.join(SRC, files[c[0]])

def trimmed(src):
    return [int(x) for x in subprocess.run(["convert", src, "-trim", "-format", "%w %h", "info:"],
                                           capture_output=True, text=True, check=True).stdout.split()]

def cut(src, dst, size):
    inner = round(size * (1 - 2 * PAD))
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from cutout_2027 import encode_webp  # ImageMagick WebP'da -quality ni e'tiborsiz qoldiradi (2026-12-07)
    encode_webp(["convert", src, "-trim", "+repage", "-filter", "Lanczos", "-resize", f"{inner}x{inner}",
                 "-background", "none", "-gravity", "center", "-extent", f"{size}x{size}", "-strip"], dst, 90)

# 2026-12-07: bu karnizlar rasmi qolip suratidagi profildan (scripts/pdf/fasad-2026-12-07/karniz_ready_sayt.py) — eski PNG bilan bosmang
KEEP = {'krn-005-35x120-karniz-tayyor', 'krn-006-50x120-karniz-tayyor', 'krn-007-35x120-karniz-tayyor',
        'krn-008-30x120-karniz-tayyor', 'krn-010-20x120-karniz-tayyor'}
done = skip = 0
for m in add:
    if m['slug'] in KEEP: continue
    src = pick(m); w, h = trimmed(src)
    size = min(2000, int(max(w, h) / (1 - 2 * PAD)) // 10 * 10)
    if size <= 1100: skip += 1; continue
    cut(src, os.path.join(OUT, f"tayyor-{m['slug']}-scene.webp"), size)
    cut(src, os.path.join(OUT, f"tayyor-{m['slug']}-scene-sm.webp"), 600)
    done += 1
print("yangilandi", done, "· manba kichik, tegilmadi", skip)
