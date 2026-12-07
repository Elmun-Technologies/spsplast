"""SPS Plast — qolip/plitka rasmlari uchun umumiy yordamchilar (rembg talab qilinmaydi).

`build_images_2027.py` va `remove_bg_2027.py` ikkalasi ham shu modulni ishlatadi:

* `resolve_src()` — `image-jobs-2027.json` dagi eski `public/catalog/2026/...` yo'llari
  (Stage 5 da o'chirilgan) `media-src/studio-2026/` dagi arxiv nusxaga yo'naltiriladi.
* `mask_path()` — `media-src/clean/<dst-nomi>.png`: fonni olib tashlash niqobi
  (8-bit kulrang, manba o'lchamida). Niqoblar repoda saqlanadi — CI va boshqa
  dasturchilarga rembg kerak emas, faqat ImageMagick.
* `compose_cutout()` — manba + niqob -> shaffof WebP: alfa 1px qisqartiriladi va
  yumshatiladi (fon "halo"si qolmasin), obyekt chegarasiga kesiladi, kvadrat
  kanvas markaziga ~7% chekka bilan joylanadi, eng uzun tomon 1200px, sifat 82.
"""
import os
import subprocess

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
CLEAN_DIR = os.path.join(ROOT, "media-src/clean")
LEGACY_PREFIX = "public/catalog/2026/"
LEGACY_DIR = "media-src/studio-2026/"
PAD = 0.07          # har tomondan chekka (kanvas ulushi)
QUALITY = "90"   # 2026-12-07: 82 → 90 (egasi: eng tiniq); build_images_2027.CUT_QUALITY bilan bir xil bo'lsin


def encode_webp(cmd, dst, quality, alpha_quality=100):
    """ImageMagick buyrug'i (chiqish faylisiz) → PNG → Pillow orqali WebP.

    2026-12-07: ImageMagick 6.9.12-98 WebP yozishda `-quality` ni E'TIBORSIZ qoldiradi (har doim libwebp
    standarti 75; JPEG'da ishlaydi). Shu sababli "q92" sahnalar ham, "q82" kesmalar ham aslida q75 edi.
    Sifat endi Pillow'da beriladi — muhitga (ImageMagick versiyasiga) bog'liq emas."""
    import io
    from PIL import Image
    r = subprocess.run([*cmd, "-depth", "8", "-define", "png:compression-level=1", "png:-"], capture_output=True)
    if r.returncode != 0 or not r.stdout:
        return False
    im = Image.open(io.BytesIO(r.stdout))
    im = im.convert("RGBA" if ("A" in im.getbands() or im.mode in ("LA", "P", "PA")) else "RGB")
    im.save(dst, "WEBP", quality=int(quality), method=6, alpha_quality=alpha_quality, exact=False)
    return os.path.exists(dst) and os.path.getsize(dst) > 500


def is_cutout_job(dst: str) -> bool:
    """Fonsiz bo'lishi kerak bo'lgan rasmlar: qolip va plitka (sahna emas)."""
    name = os.path.basename(dst)
    return "-mold-" in name or "-tile-" in name


def resolve_src(src: str) -> str:
    """Repo ildiziga nisbatan mavjud manba yo'li (yo'q bo'lsa asl yo'l qaytadi)."""
    if os.path.exists(os.path.join(ROOT, src)):
        return src
    if src.startswith(LEGACY_PREFIX):
        alt = LEGACY_DIR + src[len(LEGACY_PREFIX):]
        if os.path.exists(os.path.join(ROOT, alt)):
            return alt
    return src


def mask_path(dst: str) -> str:
    stem = os.path.splitext(os.path.basename(dst))[0]
    return os.path.join(CLEAN_DIR, stem + ".png")


def _bbox(mask: str):
    """Niqobdagi obyekt chegarasi (alfa > ~3%): (w, h, x, y) yoki None."""
    r = subprocess.run(["convert", mask, "-threshold", "3%", "-format", "%@", "info:"],
                       capture_output=True, text=True)
    g = r.stdout.strip()
    if r.returncode != 0 or "x" not in g:
        return None
    wh, x, y = g.replace("+", " ").split()
    w, h = wh.split("x")
    w, h, x, y = int(w), int(h), int(x), int(y)
    return (w, h, x, y) if w > 4 and h > 4 else None


def compose_cutout(src: str, mask: str, dst: str, size: int = 1200) -> bool:
    """`src` (repo nisbiy) + `mask` (mutlaq) -> `dst` (mutlaq) shaffof kvadrat WebP."""
    src_abs = os.path.join(ROOT, src)
    box = _bbox(mask)
    if box is None or not os.path.exists(src_abs):
        return False
    w, h, x, y = box
    inner = round(size * (1 - 2 * PAD))
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    # RGB niqob (defringe_2027.py): R = alfa, G = rang ko'paytiruvchisi (0 — qora soya). Kulrang niqob — faqat alfa.
    cs = subprocess.run(["identify", "-format", "%[channels]", mask], capture_output=True, text=True).stdout.lower()
    rgb_mask = cs.startswith("srgb") or cs.startswith("rgb")
    darken = ["(", mask, "-channel", "G", "-separate", "+channel", ")", "-compose", "Multiply", "-composite"] if rgb_mask else []
    alpha = ["-channel", "R", "-separate", "+channel"] if rgb_mask else ["-colorspace", "gray"]
    cmd = [
        "convert", src_abs, "-auto-orient", "-alpha", "off", *darken,
        "(", mask, *alpha, "-alpha", "off",
        "-morphology", "Erode", "Disk:1", "-blur", "0x0.6", ")",
        "-compose", "CopyOpacity", "-composite", "-compose", "Over",
        "-crop", f"{w}x{h}+{x}+{y}", "+repage",
        "-filter", "Lanczos", "-resize", f"{inner}x{inner}",
        "-background", "none", "-gravity", "center", "-extent", f"{size}x{size}",
        "-strip",
    ]
    return encode_webp(cmd, dst, QUALITY)


# --------------------------------------------------------------------------
# Katalogni yozish: JSON va sayt o'qiydigan TS modul bitta joydan (build_models + build_images).
# --------------------------------------------------------------------------
import json as _json

MODELS_JSON = os.path.join(ROOT, "data/models-2027.json")
MODELS_TS = os.path.join(ROOT, "src/data/models2027.ts")
TS_HEADER = (
    "// GENERATED — scripts/extract/build_models_2027.py. Qo'lda tahrirlanmasin!\n"
    "// Node testlari JSON import qila olmasligi uchun katalog .ts modul sifatida ham yoziladi.\n"
)


def write_catalog(payload):
    """data/models-2027.json + src/data/models2027.ts — bir xil formatda."""
    _json.dump(payload, open(MODELS_JSON, "w"), ensure_ascii=False, indent=1)
    open(MODELS_TS, "w").write(TS_HEADER + "export const models2027 = "
                               + _json.dumps(payload["models"], ensure_ascii=False) + ";\n")
