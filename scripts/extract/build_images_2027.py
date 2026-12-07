#!/usr/bin/env python3
"""SPS Plast — `public/catalog/2027/*.webp` generator (bosqich 0).

`data/image-jobs-2027.json` dagi har bir manba rasmini WebP ga o'tkazadi:
  sahna 1400w / 720w, qolip va plitka 1200w (HANDOFF.md 6-bo'lim).
Konvertatsiya qilinmagan (manba fayl yo'q / xato) ishlardan keyin
`models-2027.json` dagi mos rasm maydoni `null` ga qaytariladi — sayt
hech qachon mavjud bo'lmagan faylga havola bermaydi.

Qolip/plitka (`-mold-`, `-tile-`) rasmlari uchun `media-src/clean/<nom>.png`
niqobi bo'lsa, fonsiz shaffof kvadrat WebP yoziladi (`cutout_2027.py`;
niqoblar `npm run images:bg` bilan yangilanadi, bu yerda rembg kerak emas).
Eski `public/catalog/2026/...` manbalari `media-src/studio-2026/` dan olinadi.
Manba topilmasa-yu, tayyor WebP repoda bo'lsa (masalan sahna rasmlari — 2026
`-env` manbalari repoda yo'q), fayl saqlanadi va havola `null` qilinmaydi.
"""
import json
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(__file__))
from cutout_2027 import compose_cutout, encode_webp, is_cutout_job, mask_path, resolve_src, write_catalog  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
JOBS = os.path.join(ROOT, "data/image-jobs-2027.json")
MODELS = os.path.join(ROOT, "data/models-2027.json")


SCENE_QUALITY = 92  # 2026-11-25, egasi: "natija" sahnalari eng yuqori sifatda (hajm muhim emas); qolip/plitka 80 da qoladi


CUT_QUALITY = 90  # 2026-12-07, egasi: «saytda ham hammasi eng tiniq» — qolip/plitka 80 → 90 (lupa asl faylni ko'rsatadi)


def quality_for(dst: str) -> int:
    return SCENE_QUALITY if "-scene" in os.path.basename(dst) else CUT_QUALITY


def convert(src: str, dst: str, width: int) -> bool:
    q = quality_for(dst)
    src = os.path.join(ROOT, src)
    dst = os.path.join(ROOT, dst)
    if not os.path.exists(src):
        return False
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    return encode_webp(["convert", src, "-auto-orient", "-resize", f"{width}x{width}>", "-strip"], dst, q)


ENCODED = os.path.join(ROOT, "media-src/clean/encoded.json")
PIPELINE_VERSION = "3"  # "3" = 2026-12-07: sifat Pillow orqali (ImageMagick -quality ni e'tiborsiz qoldirardi). Kodlash sozlamasi (o'lcham, sifat, kesish) o'zgarsa oshiring — hammasi qayta yoziladi


def _sha(path):
    import hashlib
    with open(path, "rb") as f:
        return hashlib.sha1(f.read()).hexdigest()[:16]


def _signature(src, mask, width, dst=""):
    """Rasm imzosi: manba fayl + (bo'lsa) niqob + kenglik + pipeline versiyasi. Manba yo'q bo'lsa None."""
    src_abs = os.path.join(ROOT, src)
    if not os.path.isfile(src_abs):
        return None
    parts = [PIPELINE_VERSION, str(width), _sha(src_abs), _sha(mask) if mask else "-"]
    if quality_for(dst) != 80:  # sifat imzoda: 80 dan farqli sozlama o'zgarsa faqat o'sha turdagi rasm qayta kodlanadi
        parts.append(f"q{quality_for(dst)}")
    return ":".join(parts)


def main():
    jobs = json.load(open(JOBS))
    manifest_path = os.path.join(ROOT, "media-src/clean/manifest.json")
    manifest = json.load(open(manifest_path)) if os.path.exists(manifest_path) else {}
    ok = fail = cut = kept = stale = same = 0
    failed_dst = set()
    # Inkremental (2026-11-14): har rasm imzosi = manba + niqob + kenglik + sozlama. O'zgarmagan rasm
    # qayta kodlanmaydi. Aks holda GitHub Action (boshqa ImageMagick/libwebp) har surat yuklanganda
    # 600+ rasmni qayta yozib, ~21% kattaroq qilib qo'yardi (30.3 -> 36.8 MB, PR #45).
    encoded = json.load(open(ENCODED)) if os.path.exists(ENCODED) else {}
    for j in jobs:
        src = resolve_src(j["src"])
        mask = mask_path(j["dst"])
        name = os.path.splitext(os.path.basename(j["dst"]))[0]
        dst_abs = os.path.join(ROOT, j["dst"])
        # Niqob boshqa manba uchun yasalgan bo'lsa (masalan render o'rniga tirik surat keldi) —
        # ishlatilmaydi: fonli rasm yoziladi, `npm run images:bg` yangi niqob yasaydi.
        fresh = manifest.get(name, {}).get("src") == src
        use_mask = is_cutout_job(j["dst"]) and os.path.exists(mask) and fresh
        if is_cutout_job(j["dst"]) and os.path.exists(mask) and not fresh:
            stale += 1
            print("NIQOB ESKIRGAN (npm run images:bg)", j["dst"], file=sys.stderr)
        sig = _signature(src, mask if use_mask else None, j["w"], j["dst"])
        if sig and encoded.get(j["dst"]) == sig and os.path.exists(dst_abs):
            ok += 1
            same += 1
            cut += 1 if use_mask else 0
            continue
        if use_mask and compose_cutout(src, mask, dst_abs, j["w"]):
            ok += 1
            cut += 1
            encoded[j["dst"]] = sig
        elif convert(src, j["dst"], j["w"]):
            ok += 1
            encoded[j["dst"]] = sig
        elif not os.path.exists(os.path.join(ROOT, src)) and \
                os.path.exists(os.path.join(ROOT, j["dst"])):
            kept += 1
        else:
            fail += 1
            failed_dst.add("/" + j["dst"].replace("public/", ""))
            print("FAIL", j["src"], "->", j["dst"], file=sys.stderr)
    if failed_dst:
        bare = lambda u: (u or "").split("?", 1)[0]  # noqa: E731 — URL'da ?v= xesh bo'lishi mumkin
        data = json.load(open(MODELS))
        for m in data["models"]:
            im = m["images"]
            if bare(im["scene"]) in failed_dst:
                im["scene"] = None
            if bare(im["sceneSm"]) in failed_dst:
                im["sceneSm"] = None
            for k, v in list(im["molds"].items()):
                if bare(v) in failed_dst:
                    del im["molds"][k]
            for k, v in list(im["tiles"].items()):
                if bare(v) in failed_dst:
                    del im["tiles"][k]
        # JSON bilan birga TS modul ham (ilgari faqat JSON yozilardi — sayt eski TS'ni o'qirdi).
        write_catalog(data)
    # Yetim fayllar: hech bir job'da yo'q va kodda (src/) nomi tilga olinmagan generatsiya rasmlari
    # o'chiriladi (niqobi bilan). Masalan tirik surat render o'rnini egallasa eski `*-3d.webp`,
    # yoki surat boshqa modelga ko'chirilsa eski modelning `-mold-a.webp` i (2026-11-14: PR #44 dagi
    # noto'g'ri bog'langan 28 surat). Qo'lda qo'yilgan fayl kodda tilga olingan bo'lsa saqlanadi.
    want = {os.path.basename(j["dst"]) for j in jobs}
    src_text = ""
    for _r, _d, _f in os.walk(os.path.join(ROOT, "src")):
        for fn in _f:
            if fn.endswith((".ts", ".tsx")) and fn != "models2027.ts":
                src_text += open(os.path.join(_r, fn), encoding="utf-8").read()
    # Bazaga skript orqali qo'shilgan modellar (scripts/catalog-add-*.json) rasmlari ham saqlanadi —
    # ular statik JSON'da yo'q, lekin sayt (baza snapshot'i) ularni ko'rsatadi (2026-11-16).
    for fn in sorted(os.listdir(os.path.join(ROOT, "scripts"))):
        if fn.startswith("catalog-add-") and fn.endswith(".json"):
            src_text += open(os.path.join(ROOT, "scripts", fn), encoding="utf-8").read()
    # Bazada hozir yozilgan eski yo'llar (2026 plitka/sahna, D-dekor, eski 3D qolip) — sync skripti
    # bazani yangilaguncha uzilmasin: ro'yxat scripts/catalog-keep-2026-11-16.txt.
    # 2026-11-23: har bir sync uchun alohida ro'yxat (scripts/catalog-keep-*.txt) — hammasi o'qiladi.
    for fn in sorted(os.listdir(os.path.join(ROOT, "scripts"))):
        if fn.startswith("catalog-keep-") and fn.endswith(".txt"):
            src_text += open(os.path.join(ROOT, "scripts", fn), encoding="utf-8").read()
    pruned = 0
    cat_dir = os.path.join(ROOT, "public/catalog/2027")
    for f in os.listdir(cat_dir):
        if not f.endswith(".webp") or f in want or f in src_text:
            continue
        os.remove(os.path.join(cat_dir, f))
        stem = f[:-5]
        if os.path.exists(os.path.join(ROOT, "media-src/clean", stem + ".png")):
            os.remove(os.path.join(ROOT, "media-src/clean", stem + ".png"))
        manifest.pop(stem, None)
        pruned += 1
    # niqobi qolgan, lekin rasmi endi job'da yo'q yozuvlar
    want_stems = {w[:-5] for w in want}
    for stem in [k for k in manifest if k not in want_stems]:
        manifest.pop(stem, None)
        mp = os.path.join(ROOT, "media-src/clean", stem + ".png")
        if os.path.exists(mp):
            os.remove(mp)
        pruned += 1
    if pruned:
        json.dump(dict(sorted(manifest.items())), open(manifest_path, "w"), ensure_ascii=False, indent=1)
        print(f"yetim rasm/niqob o'chirildi: {pruned}")
    job_dst = {j["dst"] for j in jobs}
    encoded = {k: v for k, v in sorted(encoded.items()) if k in job_dst and v}
    json.dump(encoded, open(ENCODED, "w"), ensure_ascii=False, indent=0)
    total = 0
    for _r, _d, _f in os.walk(os.path.join(ROOT, "public/catalog/2027")):
        total += len(_f)
    print(f"webp ok={ok} (o'zgarmagan={same}, fonsiz={cut}, niqobi-eskirgan={stale}) manbasiz-saqlandi={kept} fail={fail} "
          f"files_in_2027={total}")


if __name__ == "__main__":
    main()
