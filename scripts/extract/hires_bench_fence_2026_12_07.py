#!/usr/bin/env python3
"""Skameyka / yevrozabor rasmlari to'liq o'lchamda (2026-12-07, egasi: «saytda tiniq emas»).

  python3 scripts/extract/hires_bench_fence_2026_12_07.py <ochilgan ZIP papkasi>   # SPS_sayt_katalog_2_skameyka_zabor.zip

Sabab: `build_ready_bench_fence_2027.py` 4000 px manbadan atigi 1400 px (surat) / 800 px (kesma) fayl chiqarardi —
model sahifasidagi kvadrat oyna retina ekranda ~1300 qurilma pikseli, yotiq surat `cover` bilan balandligi (990 px)
bo'yicha cho'zilib xira ko'rinardi. Endi: surat 2600 px gacha q92, kesma 1600 px q90 (manba kichik bo'lsa
kattalashtirilmaydi). Fayl NOMLARI o'zgarmaydi → JSON / baza sync kerak emas.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from build_ready_bench_fence_2027 import slugify  # noqa: E402
from build_ready_fasad_2027 import OUT_IMG, ROOT, cutout, photo  # noqa: E402

PHOTO_W, CUT_W, FENCE_W = 2600, 1600, 2000
src = os.path.abspath(sys.argv[1])
models = json.load(open(os.path.join(ROOT, "data", "models-2027.json"), encoding="utf-8"))["models"]
by_code = {m["code"]: m for m in models if m["code"] and not m["section"].startswith("tayyor_")}
by_slug = {m["slug"]: m for m in models}
n = 0


def diff(a, b):
    """Ikki rasmning 48x48 kulrang fondagi o'rtacha farqi (0..255) — bir manbadanmi, shuni bilish uchun."""
    from PIL import Image, ImageChops, ImageStat

    def thumb(p):
        im = Image.open(p).convert("RGBA")
        bg = Image.new("RGBA", im.size, (128, 128, 128, 255))
        bg.alpha_composite(im)
        return bg.convert("L").resize((48, 48), Image.LANCZOS)
    x, y = Image.open(a).size, Image.open(b).size
    if abs(x[0] / x[1] - y[0] / y[1]) > 0.03:
        return 255
    return ImageStat.Stat(ImageChops.difference(thumb(a), thumb(b))).mean[0]


def img(rel):
    return os.path.join(src, rel)


def out(name, must=True):
    p = os.path.join(OUT_IMG, name)
    return p if (os.path.exists(p) or not must) else None


def do(fn, s, name, *a, **k):
    """Faqat saytda allaqachon bor fayl qayta yoziladi (yangi nom paydo bo'lmaydi)."""
    global n
    dst = out(name)
    if not dst:
        return
    tmp = dst + ".tmp.webp"
    fn(img(s), tmp, *a, **k)
    d = diff(dst, tmp)
    if d > 12:  # shu nom keyin boshqa manbadan (tirik surat, render) yozilgan — tegilmaydi
        os.remove(tmp)
        print(f"  o'tkazildi (boshqa manba, farq {d:.0f}): {name}")
        return
    os.replace(tmp, dst)
    n += 1


for r in json.load(open(os.path.join(src, "data", "skameyka.json"), encoding="utf-8")):
    real = r.get("scene_type") == "haqiqiy surat"
    r3d = "" if real else "-3d"
    mold = by_code.get(r.get("site_code") or "")
    if mold is None:
        mslug = f"skameyka-{slugify(r['code'])}"
        mold = by_slug.get(mslug) or {"slug": mslug, "section": "skameyka"}
        stem = f"skameyka-{mslug}"
    else:
        stem = f"{mold['section']}-{mold['slug']}"
    do(cutout, r["img_qolip"], f"{stem}-qolip.webp", CUT_W, quality=90)
    do(cutout, r["img_mahsulot"], f"{stem}-mahsulot{r3d}.webp", CUT_W, quality=90)
    if real:
        do(photo, r["img_sahna"], f"{stem}-scene.webp", PHOTO_W, quality=92)
        do(photo, r["img_sahna"], f"{stem}-scene-sm.webp", 720, quality=90)
    slug = f"{mold['slug']}-tayyor"
    for name in (f"tayyor-{slug}-foto{r3d}.webp", f"tayyor-{slug}-sahna{r3d}.webp"):
        do(photo, r["img_sahna"], name, PHOTO_W, quality=92)
    do(photo, r["img_sahna"], f"tayyor-{slug}-foto-sm{r3d}.webp", 720, quality=90)

for r in json.load(open(os.path.join(src, "data", "zabor.json"), encoding="utf-8")):
    slug = f"{by_code[r['code']]['slug']}-tayyor"
    do(cutout, r["img_mahsulot"], f"tayyor-{slug}-scene-3d.webp", FENCE_W, pad=0.05, quality=90)
    do(cutout, r["img_mahsulot"], f"tayyor-{slug}-scene-sm-3d.webp", 600, pad=0.05, quality=90)
    do(photo, r["img_sahna"], f"tayyor-{slug}-sahna-3d.webp", PHOTO_W, quality=92)
print("qayta yozildi:", n)
